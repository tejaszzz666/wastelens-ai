import argparse
import json
from pathlib import Path


def evaluate(y_true, y_pred, labels=None):
    from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score
    return {"accuracy": accuracy_score(y_true, y_pred), "precision": precision_score(y_true, y_pred, average="weighted", zero_division=0), "recall": recall_score(y_true, y_pred, average="weighted", zero_division=0), "f1": f1_score(y_true, y_pred, average="weighted", zero_division=0), "per_class": classification_report(y_true, y_pred, labels=labels, output_dict=True, zero_division=0), "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate saved predictions on a held-out test set.")
    parser.add_argument("--predictions", type=Path, required=True, help="JSON with y_true and y_pred arrays")
    args = parser.parse_args(); payload = json.loads(args.predictions.read_text(encoding="utf-8")); print(json.dumps(evaluate(payload["y_true"], payload["y_pred"], payload.get("labels")), indent=2))
