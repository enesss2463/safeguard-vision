import cv2
import csv
import os
import requests
import base64
import numpy as np
from datetime import datetime


ROBOFLOW_API_KEY = "q47a6yR35JohXYe5665d"
ROBOFLOW_MODEL = "hard-hat-workers/13"
ROBOFLOW_URL = f"https://detect.roboflow.com/{ROBOFLOW_MODEL}"


class SafeGuardDetector:
    def __init__(self):
        self.log_path = os.path.join("data", "logs", "violations.csv")
        self._init_log()

        self.colors = {
            "helmet": (0, 200, 0),      # Yeşil - kask var
            "head": (0, 0, 255),         # Kırmızı - kask yok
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

    def _call_api(self, frame):
        img_b64 = self._encode_image(frame)
        response = requests.post(
            ROBOFLOW_URL,
            params={"api_key": ROBOFLOW_API_KEY, "confidence": 40, "overlap": 30},
            data=img_b64,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )
        return response.json()

    def analyze_frame(self, frame, frame_id: int = 0):
        h, w = frame.shape[:2]
        detections = []
        violations = []

        try:
            result = self._call_api(frame)
            predictions = result.get("predictions", [])

            has_head_without_helmet = False

            for pred in predictions:
                label = pred["class"].lower()
                conf = pred["confidence"]
                x = int(pred["x"] - pred["width"] / 2)
                y = int(pred["y"] - pred["height"] / 2)
                x2 = int(pred["x"] + pred["width"] / 2)
                y2 = int(pred["y"] + pred["height"] / 2)

                detections.append({
                    "label": label,
                    "confidence": conf,
                    "bbox": (x, y, x2, y2),
                })

                if label == "head":
                    has_head_without_helmet = True

        except Exception as e:
            detections.append({"label": f"API Hatası: {e}", "confidence": 0, "bbox": (0,0,0,0)})

        if has_head_without_helmet:
            violations.append("Baret eksik")
            self.log_violation("Baret eksik", 0.99, frame_id)

        annotated = self.draw_annotations(frame.copy(), detections, violations)
        return annotated, detections, violations

    def draw_annotations(self, frame, detections, violations):
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            label = det["label"]
            conf = det["confidence"]

            if "hata" in label.lower():
                continue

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