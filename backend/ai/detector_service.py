from datetime import datetime, timezone
import os
from pathlib import Path
from typing import Any


class DetectorService:
    """Optional YOLO detector for live bounding-box inference."""

    def __init__(self, model_dir: Path, threshold: float = 0.35):
        self.model_dir = model_dir
        self.threshold = threshold
        self.model: Any = None
        self.device = "cpu"
        self.load_error: str | None = None
        self.model_version = "giz-yolo-not-trained"
        self.guard_model: Any = None
        self.load_model()

    def load_model(self):
        try:
            import torch
            from ultralytics import YOLO
            checkpoint = self.model_dir / "giz_yolo.pt"
            guard_checkpoint = self.model_dir.parents[2] / "yolo11n.pt"
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            if not checkpoint.exists():
                self.load_error = "No GIZ YOLO checkpoint found; live boxes are unavailable."
                return
            self.model = YOLO(str(checkpoint))
            if guard_checkpoint.exists() and os.getenv("DISABLE_SCENE_GUARD", "false").lower() != "true":
                self.guard_model = YOLO(str(guard_checkpoint))
            if self.device == "cpu":
                torch.set_num_threads(1)
            self.model_version = checkpoint.name
        except ImportError:
            self.load_error = "Install ultralytics to enable live object detection."
        except Exception as exc:
            self.load_error = f"Detector unavailable: {exc}"

    def get_status(self):
        return {"available": self.model is not None, "status": "ready" if self.model else "manual_fallback", "device": self.device, "model_name": "WasteLens GIZ YOLO", "model_version": self.model_version, "message": "Live bounding-box detection available." if self.model else self.load_error}

    def predict(self, data: bytes):
        if self.model is None:
            return {"detections": [], "inference_status": "manual_fallback", "inference_timestamp": datetime.now(timezone.utc).isoformat(), **self.get_status()}
        from PIL import Image
        import io
        image = Image.open(io.BytesIO(data)).convert("RGB")
        image_width, image_height = image.size
        if self.guard_model is not None:
            guard = self.guard_model.predict(source=image, conf=0.35, classes=[0], device=self.device, imgsz=512, max_det=5, verbose=False)[0]
            if guard.boxes is not None and len(guard.boxes):
                areas = []
                for coordinates in guard.boxes.xyxy.tolist():
                    x1, y1, x2, y2 = coordinates
                    areas.append(max(0, x2 - x1) * max(0, y2 - y1) / max(1, image_width * image_height))
                if max(areas, default=0) > 0.22:
                    return {"detections": [], "image_width": image_width, "image_height": image_height, "blocked_reason": "person_present", "inference_status": "rejected_scene", "inference_timestamp": datetime.now(timezone.utc).isoformat(), **self.get_status(), "message": "Human detected. Point the camera at one device or part."}
        result = self.model.predict(source=image, conf=self.threshold, device=self.device, imgsz=512, max_det=10, verbose=False)[0]
        detections = []
        for box in result.boxes:
            coordinates = [round(float(value), 2) for value in box.xyxy[0].tolist()]
            class_id = int(box.cls[0])
            detections.append({"label": result.names[class_id], "confidence": round(float(box.conf[0]), 4), "box": coordinates})
        height, width = result.orig_shape
        return {"detections": detections, "image_width": width, "image_height": height, "inference_status": "inferred", "inference_timestamp": datetime.now(timezone.utc).isoformat(), **self.get_status()}
