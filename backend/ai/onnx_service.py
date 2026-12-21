"""Torch-free inference for small servers. Uses the files made by export_onnx.py."""
import ast
import io
import json
from datetime import datetime, timezone

import numpy as np
from PIL import Image, ImageOps

from .detector_service import DetectorService
from .model_service import ModelService


def _session(path):
    import onnxruntime as ort
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False
    return ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])


def _now():
    return datetime.now(timezone.utc).isoformat()


class OnnxModelService(ModelService):
    def load_model(self):
        try:
            self.model = _session(self.model_dir / "wastelens_mobilenetv3.onnx")
            meta = self.model.get_modelmeta().custom_metadata_map
            self.labels = json.loads(meta["labels"])
            self.model_name = "WasteLens MobileNetV3"
            self.model_version = meta.get("version", "onnx")
        except Exception as exc:
            self.model = None
            self.load_error = f"Model unavailable: {exc}"
        return self.get_model_status()

    def predict(self, data: bytes) -> dict:
        if self.model is None:
            return super().predict(data)
        image = self.preprocess_image(data).resize((224, 224), Image.BILINEAR)
        pixels = np.asarray(image, dtype=np.float32) / 255.0
        pixels = (pixels - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        tensor = pixels.transpose(2, 0, 1)[None].astype(np.float32)
        logits = self.model.run(None, {"image": tensor})[0][0]
        probabilities = np.exp(logits - logits.max())
        probabilities /= probabilities.sum()
        top = [{"category": self.labels[int(i)], "confidence": float(probabilities[i])}
               for i in np.argsort(probabilities)[::-1][:3]]
        confidence = top[0]["confidence"]
        category = top[0]["category"] if confidence >= self.threshold else "Unknown / unsupported"
        return {"category": category, "confidence": confidence, "top_predictions": top, "model_name": self.model_name,
                "model_version": self.model_version, "inference_timestamp": _now(), "inference_status": "inferred",
                "is_genuine_model_inference": True, "message": "Confidence is not accuracy; calibrate on held-out data."}


def _nms(boxes, scores, limit=10, iou_limit=0.7):
    order, keep = scores.argsort()[::-1], []
    while order.size and len(keep) < limit:
        best, rest = order[0], order[1:]
        keep.append(best)
        left_top = np.maximum(boxes[best, :2], boxes[rest, :2])
        right_bottom = np.minimum(boxes[best, 2:], boxes[rest, 2:])
        overlap = np.prod(np.clip(right_bottom - left_top, 0, None), axis=1)
        areas = np.prod(boxes[:, 2:] - boxes[:, :2], axis=1)
        order = rest[overlap / (areas[best] + areas[rest] - overlap + 1e-9) <= iou_limit]
    return keep


class OnnxDetectorService(DetectorService):
    def load_model(self):
        try:
            self.model = _session(self.model_dir / "giz_yolo.onnx")
            self.names = ast.literal_eval(self.model.get_modelmeta().custom_metadata_map["names"])
            self.model_version = "giz_yolo.onnx"
        except Exception as exc:
            self.model = None
            self.load_error = f"Detector unavailable: {exc}"

    def predict(self, data: bytes):
        if self.model is None:
            return super().predict(data)
        source = Image.open(io.BytesIO(data))
        source.draft("RGB", (1024, 1024))  # decode large JPEGs at reduced size to save memory
        image = ImageOps.exif_transpose(source).convert("RGB")
        width, height = image.size
        size = 512
        scale = min(size / width, size / height)
        new_width, new_height = round(width * scale), round(height * scale)
        left, top = (size - new_width) // 2, (size - new_height) // 2
        canvas = Image.new("RGB", (size, size), (114, 114, 114))
        canvas.paste(image.resize((new_width, new_height), Image.BILINEAR), (left, top))
        tensor = (np.asarray(canvas, dtype=np.float32) / 255.0).transpose(2, 0, 1)[None]
        # Output rows: centre x, centre y, width, height, then one score per class.
        output = self.model.run(None, {self.model.get_inputs()[0].name: tensor})[0][0].T
        class_ids = output[:, 4:].argmax(axis=1)
        scores = output[:, 4:].max(axis=1)
        mask = scores >= self.threshold
        output, class_ids, scores = output[mask], class_ids[mask], scores[mask]
        boxes = np.concatenate([output[:, :2] - output[:, 2:4] / 2, output[:, :2] + output[:, 2:4] / 2], axis=1)
        boxes = (boxes - [left, top, left, top]) / scale
        boxes = np.clip(boxes, 0, [width, height, width, height])
        # Offset boxes by class so suppression only happens within a class.
        keep = _nms(boxes + class_ids[:, None] * (max(width, height) + 1), scores)
        detections = [{"label": self.names[int(class_ids[i])], "confidence": round(float(scores[i]), 4),
                       "box": [round(float(v), 2) for v in boxes[i]]} for i in keep]
        return {"detections": detections, "image_width": width, "image_height": height, "inference_status": "inferred",
                "inference_timestamp": _now(), **self.get_status()}
