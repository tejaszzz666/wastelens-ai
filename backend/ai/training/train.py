"""Reproducible transfer-learning trainer for the WasteLens taxonomy.

Run from the repository root with PYTHONPATH=backend. The script never runs at
application startup and only downloads torchvision weights when --pretrained
is explicitly provided.
"""
import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path


def build_parser():
    parser = argparse.ArgumentParser(description="Fine-tune MobileNetV3 on licensed WasteLens images.")
    parser.add_argument("--annotations", type=Path, default=Path("data/annotations.csv"))
    parser.add_argument("--root", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, default=Path("backend/ai/models"))
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--patience", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--labels", type=str, default=None, help="Optional comma-separated label list; otherwise derive labels from the annotation file.")
    parser.add_argument("--pretrained", action="store_true", help="Explicitly load documented torchvision MobileNetV3 weights.")
    return parser


def read_rows(path: Path):
    with path.open(newline="", encoding="utf-8") as stream:
        return [row for row in csv.DictReader(stream) if not row.get("image_path", "").startswith("#")]


def grouped_split(rows, seed: int):
    groups = defaultdict(list)
    for row in rows:
        groups[row.get("source_id") or row["image_path"]].append(row)
    keys = list(groups); random.Random(seed).shuffle(keys)
    total = len(keys); train_end = max(1, int(total * 0.70)); val_end = max(train_end + 1, int(total * 0.85))
    return [row for key in keys[:train_end] for row in groups[key]], [row for key in keys[train_end:val_end] for row in groups[key]], [row for key in keys[val_end:] for row in groups[key]]


def main():
    args = build_parser().parse_args(); random.seed(args.seed)
    try:
        import torch
        from PIL import Image
        from torch.utils.data import DataLoader, Dataset
        from torchvision import models, transforms
    except ImportError as exc:
        raise SystemExit("Install optional torch, torchvision and pillow before training: " + str(exc))
    from ai.taxonomy import LABELS
    if not args.annotations.exists(): raise SystemExit(f"Annotation file not found: {args.annotations}")
    rows = read_rows(args.annotations)
    invalid = [row for row in rows if row.get("label") not in LABELS or not (args.root / row["image_path"]).exists()]
    if invalid: raise SystemExit(f"Found {len(invalid)} invalid rows; run dataset validation first.")
    requested_labels = [label.strip() for label in args.labels.split(",") if label.strip()] if args.labels else None
    label_names = requested_labels or [label for label in LABELS if any(row["label"] == label for row in rows)]
    if not label_names: raise SystemExit("No valid labels found in the annotation file.")
    if any(row["label"] not in label_names for row in rows): raise SystemExit("Annotation labels do not match --labels.")
    train_rows, val_rows, test_rows = grouped_split(rows, args.seed)
    mapping = {label: index for index, label in enumerate(label_names)}
    class WasteDataset(Dataset):
        def __init__(self, records, transform): self.records, self.transform = records, transform
        def __len__(self): return len(self.records)
        def __getitem__(self, index):
            row = self.records[index]
            image = Image.open(args.root / row["image_path"]).convert("RGB")
            return self.transform(image), mapping[row["label"]]
    train_transform = transforms.Compose([transforms.Resize((224, 224)), transforms.RandomHorizontalFlip(), transforms.RandomRotation(8), transforms.ColorJitter(brightness=.15, contrast=.15), transforms.ToTensor(), transforms.Normalize([.485,.456,.406],[.229,.224,.225])])
    eval_transform = transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor(), transforms.Normalize([.485,.456,.406],[.229,.224,.225])])
    train_loader = DataLoader(WasteDataset(train_rows, train_transform), batch_size=args.batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(WasteDataset(val_rows, eval_transform), batch_size=args.batch_size, shuffle=False, num_workers=0)
    test_loader = DataLoader(WasteDataset(test_rows, eval_transform), batch_size=args.batch_size, shuffle=False, num_workers=0)
    weights = models.MobileNet_V3_Large_Weights.DEFAULT if args.pretrained else None
    if args.pretrained: print("Loading legitimate torchvision MobileNetV3 weights from the documented PyTorch model registry.")
    model = models.mobilenet_v3_large(weights=weights)
    model.classifier[3] = torch.nn.Linear(model.classifier[3].in_features, len(label_names))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu"); model.to(device)
    counts = Counter(row["label"] for row in train_rows); class_weights = torch.tensor([len(train_rows) / max(1, counts[label]) for label in label_names], dtype=torch.float32, device=device)
    criterion = torch.nn.CrossEntropyLoss(weight=class_weights); optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    args.output.mkdir(parents=True, exist_ok=True); best_loss = float("inf"); stale = 0; history = []
    def run_epoch(loader, training):
        model.train(training); loss_total = correct = seen = 0
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            if training: optimizer.zero_grad()
            output = model(images); loss = criterion(output, labels)
            if training: loss.backward(); optimizer.step()
            loss_total += loss.item() * labels.size(0); correct += (output.argmax(1) == labels).sum().item(); seen += labels.size(0)
        return loss_total / max(1, seen), correct / max(1, seen)
    for epoch in range(1, args.epochs + 1):
        train_loss, train_accuracy = run_epoch(train_loader, True); val_loss, val_accuracy = run_epoch(val_loader, False)
        entry = {"epoch": epoch, "train_loss": train_loss, "train_accuracy": train_accuracy, "val_loss": val_loss, "val_accuracy": val_accuracy}; history.append(entry); print(json.dumps(entry))
        if val_loss < best_loss: best_loss, stale = val_loss, 0; torch.save({"model_state": model.state_dict(), "version": f"wastelens-mobilenetv3-epoch-{epoch}", "labels": label_names}, args.output / "wastelens_mobilenetv3.pt")
        else: stale += 1
        if stale >= args.patience: break
    (args.output / "training_history.json").write_text(json.dumps({"device": str(device), "seed": args.seed, "splits": {"train": len(train_rows), "validation": len(val_rows), "test": len(test_rows)}, "class_distribution": dict(Counter(row["label"] for row in rows)), "history": history}, indent=2), encoding="utf-8")
    test_loss, test_accuracy = run_epoch(test_loader, False); print(json.dumps({"held_out_test_loss": test_loss, "held_out_test_accuracy": test_accuracy, "checkpoint": str(args.output / 'wastelens_mobilenetv3.pt')}))


if __name__ == "__main__": main()
