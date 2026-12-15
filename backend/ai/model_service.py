from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from .preprocessing import preprocess_image
from .taxonomy import LABELS


class ModelService:
    """Honest model wrapper: ImageNet is never relabelled as e-waste."""

    def __init__(self, model_dir: Path, threshold: float = 0.55):
        self.model_dir = model_dir
        self.threshold = threshold
        self.model: Any = None
        self.device = "cpu"
        self.load_error: str | None = None
        self.model_name = "MobileNetV3-Large"
        self.model_version = "imagenet-init-1.0"
        self.labels = LABELS
        self.load_model()

    def load_model(self) -> dict:
        """Load only a WasteLens checkpoint if present; otherwise stay manual."""
        try:
            import torch
            import torchvision.models as models
            checkpoint = self.model_dir / "wastelens_mobilenetv3.pt"
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            if checkpoint.exists():
                payload = torch.load(checkpoint, map_location=self.device)
                self.labels = payload.get("labels", LABELS) if isinstance(payload, dict) else LABELS
                self.model = models.mobilenet_v3_large(weights=None)
                self.model.classifier[3] = torch.nn.Linear(self.model.classifier[3].in_features, len(self.labels))
                self.model.load_state_dict(payload["model_state"] if "model_state" in payload else payload)
                self.model.to(self.device).eval()
                self.model_name = "WasteLens MobileNetV3"
                self.model_version = payload.get("version", "local-checkpoint") if isinstance(payload, dict) else "local-checkpoint"
            else:
                self.load_error = "No WasteLens-specific checkpoint found; manual assessment is active."
        except ImportError:
            self.load_error = "Optional torch/torchvision packages are not installed."
        except Exception as exc:
            self.load_error = f"Model unavailable: {exc}"
        return self.get_model_status()

    def get_model_status(self) -> dict:
        trained = self.model is not None and self.model_name.startswith("WasteLens")
        return {"available": trained, "status": "ready" if trained else "manual_fallback", "device": self.device,
                "model_name": self.model_name, "model_version": self.model_version,
                "message": "Genuine e-waste inference available." if trained else self.load_error}

    def get_model_info(self) -> dict:
        return {**self.get_model_status(), "taxonomy": self.labels, "threshold": self.threshold,
                "pretrained_source": "Torchvision MobileNetV3 architecture; weights are local and only used after e-waste fine-tuning.",
                "calibration": "Not established until a held-out validation set is evaluated."}

    def preprocess_image(self, data: bytes):
        return preprocess_image(data)

    def get_prediction_confidence(self, probabilities: list[float]) -> float:
        return max(probabilities) if probabilities else 0.0

    def predict(self, data: bytes) -> dict:
        image = self.preprocess_image(data)
        timestamp = datetime.now(timezone.utc).isoformat()
        unknown_label = "Unknown / unsupported"
        if self.model is None:
            return {"category": unknown_label, "confidence": None, "top_predictions": [], "model_name": "Manual assessment",
                    "model_version": "n/a", "inference_timestamp": timestamp, "inference_status": "manual_fallback",
                    "is_genuine_model_inference": False, "message": self.load_error}
        import torch
        from torchvision import transforms
        tensor = transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor(),
                                     transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])(image).unsqueeze(0).to(self.device)
        with torch.inference_mode():
            probabilities = torch.softmax(self.model(tensor), dim=1)[0]
        values, indexes = torch.topk(probabilities, min(3, len(self.labels)))
        top = [{"category": self.labels[int(i)], "confidence": float(v)} for v, i in zip(values, indexes)]
        confidence = top[0]["confidence"] if top else 0.0
        category = top[0]["category"] if confidence >= self.threshold else unknown_label
        return {"category": category, "confidence": confidence, "top_predictions": top, "model_name": self.model_name,
                "model_version": self.model_version, "inference_timestamp": timestamp, "inference_status": "inferred",
                "is_genuine_model_inference": True, "message": "Confidence is not accuracy; calibrate on held-out data."}
