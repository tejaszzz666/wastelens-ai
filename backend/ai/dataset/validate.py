import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path
from PIL import Image
from ai.taxonomy import LABELS


def validate(csv_path: Path, root: Path) -> dict:
    errors, hashes, labels = [], set(), Counter()
    with csv_path.open(newline="", encoding="utf-8") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            path = root / row["image_path"]
            if row.get("label") not in LABELS: errors.append(f"line {line}: unknown label")
            if not path.exists(): errors.append(f"line {line}: missing image {path}"); continue
            try:
                with Image.open(path) as image: image.verify()
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                if digest in hashes: errors.append(f"line {line}: duplicate image")
                hashes.add(digest); labels[row["label"]] += 1
            except Exception as exc: errors.append(f"line {line}: invalid image ({exc})")
    return {"valid": not errors, "errors": errors, "class_distribution": dict(labels), "images": sum(labels.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("csv_path", type=Path); parser.add_argument("--root", type=Path, default=Path("."))
    print(validate(parser.parse_args().csv_path, parser.parse_args().root))
