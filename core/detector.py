import cv2
import csv
import os
import requests
import base64
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime


ROBOFLOW_URL = "https://detect.roboflow.com"
HELMET_MODEL = "hard-hat-workers/13"
VEST_MODEL = "construction-safety-gsnvb/1"

VIOLATIONS = {"head": "Baret eksik", "no-vest": "Yelek eksik"}
OPPOSITES = ({"helmet", "head"}, {"vest", "no-vest"})


def _overlap(a, b):
    """İki kutunun kesişim / birleşim oranı (0-1)."""
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0
    area = sum((x2 - x1) * (y2 - y1) for x1, y1, x2, y2 in (a, b))
    return w * h / (area - w * h)


class SafeGuardDetector:
    def __init__(self):
        self.api_key = os.environ.get("ROBOFLOW_API_KEY", "").strip()
        if not self.api_key:
            raise RuntimeError(
                "ROBOFLOW_API_KEY ortam değişkeni tanımlı değil. "
                "Roboflow API anahtarınızı bu değişkene atayıp uygulamayı yeniden başlatın "
                "(ayrıntılar README.md, Kurulum bölümünde)."
            )

        self.log_path = os.path.join("data", "logs", "violations.csv")
        self._init_log()

        self.colors = {
            "helmet": (0, 200, 0),      # Yeşil - kask var
            "head": (0, 0, 255),         # Kırmızı - kask yok
            "vest": (0, 200, 0),         # Yeşil - yelek var
            "no-vest": (0, 0, 255),      # Kırmızı - yelek yok
            "person": (255, 165, 0),     # Turuncu - kişi
        }

    def _init_log(self):
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        if not os.path.exists(self.log_path):
            with open(self.log_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "violation_type", "confidence", "frame"])

    def log_violation(self, violation_type: str, confidence: float, frame_id: int = 0):
        with open(self.log_path, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                violation_type,
                round(confidence, 3),
                frame_id,
            ])

    def _encode_image(self, frame):
        _, buffer = cv2.imencode(".jpg", frame)
        return base64.b64encode(buffer).decode("utf-8")

    def _call_api(self, img_b64, model):
        try:
            response = requests.post(
                f"{ROBOFLOW_URL}/{model}",
                params={"api_key": self.api_key, "confidence": 40, "overlap": 30},
                data=img_b64,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=10,
            )
        except requests.RequestException as e:
            # İstisna metni API anahtarını içeren URL'yi taşır, bu yüzden gösterilmez
            raise RuntimeError(
                f"Roboflow'a ulaşılamadı ({type(e).__name__}). İnternet bağlantınızı kontrol edin."
            ) from None
        if not response.ok:
            raise RuntimeError(
                f"Roboflow isteği reddetti (HTTP {response.status_code}). "
                "ROBOFLOW_API_KEY değerini ve hesap kotanızı kontrol edin."
            )
        return response.json()["predictions"]

    def analyze_frame(self, frame, frame_id: int = 0):
        img_b64 = self._encode_image(frame)
        with ThreadPoolExecutor() as pool:
            helmet_preds, vest_preds = pool.map(
                lambda model: self._call_api(img_b64, model), (HELMET_MODEL, VEST_MODEL)
            )

        # Yelek modelinin baret ve kişi sınıfları atlanır, onlar baret modelinden gelir
        predictions = helmet_preds + [p for p in vest_preds if "vest" in p["class"].lower()]

        detections = []
        for pred in predictions:
            detections.append({
                "label": pred["class"].lower(),
                "confidence": pred["confidence"],
                "bbox": (
                    int(pred["x"] - pred["width"] / 2),
                    int(pred["y"] - pred["height"] / 2),
                    int(pred["x"] + pred["width"] / 2),
                    int(pred["y"] + pred["height"] / 2),
                ),
            })

        # Model aynı kişiye hem "vest" hem "no-vest" diyebiliyor: güveni yüksek olan kalır.
        # shortcut: neredeyse üst üste duran iki farklı kişi de tek sayılır, sorun olursa kişi takibi eklenmeli
        detections = [
            d for d in detections
            if not any(
                {d["label"], o["label"]} in OPPOSITES
                and o["confidence"] > d["confidence"]
                and _overlap(d["bbox"], o["bbox"]) > 0.5
                for o in detections
            )
        ]

        violations = []
        for label, violation in VIOLATIONS.items():
            confidences = [d["confidence"] for d in detections if d["label"] == label]
            if confidences:
                violations.append(violation)
                self.log_violation(violation, max(confidences), frame_id)

        annotated = self.draw_annotations(frame.copy(), detections, violations)
        return annotated, detections, violations

    def draw_annotations(self, frame, detections, violations):
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            label = det["label"]
            conf = det["confidence"]

            color = self.colors.get(label, (200, 200, 200))
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame, f"{label} {conf:.2f}",
                (x1, max(y1 - 8, 10)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2
            )

        if violations:
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (350, 30 * len(violations) + 20),
                          (0, 0, 180), -1)
            cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
            for i, v in enumerate(set(violations)):
                cv2.putText(
                    frame, f"! {v}",
                    (10, 25 + i * 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2
                )

        return frame