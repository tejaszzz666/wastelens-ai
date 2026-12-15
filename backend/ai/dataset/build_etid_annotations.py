"""Build a WasteLens classification CSV from the ETID folder layout."""
import argparse
import csv
import hashlib
from pathlib import Path


LABEL_MAP = {
    "battery": "Battery",
    "cable": "Cable / cord",
    "keyboard": "Keyboard",
    "laptop": "Laptop",
    "mobile": "Smartphone",
    "mobile phone": "Smartphone",
    "mouse": "Mouse",
    "pcb": "Circuit board / PCB",
}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("data/raw/etid"))
    parser.add_argument("--output", type=Path, default=Path("data/annotations.csv"))
    parser.add_argument("--data-root", type=Path, default=Path("data"))
    args = parser.parse_args()
    rows = []
    skipped = 0
    hashes = set()
    for image in args.root.rglob("*"):
        if not image.is_file() or image.suffix.lower() not in IMAGE_EXTENSIONS or "__MACOSX" in image.parts:
            continue
        label = LABEL_MAP.get(image.parent.name.strip().lower())
        if not label:
            skipped += 1
            continue
        digest = hashlib.sha256(image.read_bytes()).hexdigest()
        if digest in hashes:
            skipped += 1
            continue
        hashes.add(digest)
        relative = image.relative_to(args.data_root).as_posix()
        rows.append({"image_path": relative, "label": label, "source_id": f"etid_{image.stem}"})
    if not rows:
        raise SystemExit(f"No ETID images found under {args.root}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["image_path", "label", "source_id"])
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda row: row["image_path"]))
    print(f"Wrote {len(rows)} annotations to {args.output}; skipped {skipped} unsupported files.")


if __name__ == "__main__":
    main()
