"""Çalıştırma: python -m unittest tests.test_detector"""
import os
import unittest
from unittest.mock import Mock, patch

import numpy as np
import requests

from core.detector import VEST_MODEL, SafeGuardDetector

FRAME = np.zeros((100, 100, 3), np.uint8)


def pred(label):
    return {"class": label, "confidence": 0.9, "x": 50, "y": 50, "width": 20, "height": 20}


class AnalyzeFrameTest(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, {"ROBOFLOW_API_KEY": "test"}), patch.object(SafeGuardDetector, "_init_log"):
            self.detector = SafeGuardDetector()
        self.detector.log_violation = Mock()

    def analyze(self, helmet, vest):
        def post(url, **_):
            labels = vest if url.endswith(VEST_MODEL) else helmet
            return Mock(ok=True, json=lambda: {"predictions": [pred(x) for x in labels]})
        with patch("core.detector.requests.post", post):
            return self.detector.analyze_frame(FRAME)

    def test_violations(self):
        self.assertEqual(self.analyze(["helmet"], ["vest"])[2], [])
        self.assertEqual(self.analyze(["head"], ["no-vest"])[2], ["Baret eksik", "Yelek eksik"])

    def test_vest_model_adds_only_vest_classes(self):
        detections = self.analyze(["helmet"], ["vest", "helmet", "no-helmet", "person"])[1]
        self.assertEqual([d["label"] for d in detections], ["helmet", "vest"])

    def test_api_failure_is_never_reported_as_safe(self):
        with patch("core.detector.requests.post", return_value=Mock(ok=False, status_code=401)):
            self.assertRaisesRegex(RuntimeError, "401", self.detector.analyze_frame, FRAME)
        error = requests.ConnectionError("https://x/?api_key=test")
        with patch("core.detector.requests.post", side_effect=error):
            with self.assertRaises(RuntimeError) as caught:
                self.detector.analyze_frame(FRAME)
        self.assertNotIn("api_key", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
