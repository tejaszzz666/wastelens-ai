"""Convert the trained .pt checkpoints to ONNX. Run locally after every retrain:
    python backend/ai/export_onnx.py
Needs torch, torchvision, ultralytics and onnx (not needed on the server).
"""
from pathlib import Path
import json
import onnx
import torch
import torchvision.models as models
from ultralytics import YOLO

MODEL_DIR = Path(__file__).resolve().parent / "models"


def export_classifier():
    payload = torch.load(MODEL_DIR / "wastelens_mobilenetv3.pt", map_location="cpu")
    labels = payload["labels"]
    model = models.mobilenet_v3_large(weights=None)
    model.classifier[3] = torch.nn.Linear(model.classifier[3].in_features, len(labels))
    model.load_state_dict(payload.get("model_state", payload))
    model.eval()
    target = MODEL_DIR / "wastelens_mobilenetv3.onnx"
    torch.onnx.export(model, torch.zeros(1, 3, 224, 224), str(target), input_names=["image"],
                      output_names=["logits"], opset_version=17, dynamo=False)
    graph = onnx.load(str(target))
    for key, value in {"labels": json.dumps(labels), "version": str(payload.get("version", "local-checkpoint"))}.items():
        entry = graph.metadata_props.add()
        entry.key, entry.value = key, value
    onnx.save(graph, str(target))
    print("wrote", target)


def export_detector():
    print("wrote", YOLO(str(MODEL_DIR / "giz_yolo.pt")).export(format="onnx", imgsz=512, opset=17))


if __name__ == "__main__":
    export_classifier()
    export_detector()
