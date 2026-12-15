"""Prepare the downloaded GIZ YOLO export for Ultralytics training."""
import argparse
import random
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=Path("data/raw/giz_yolo/YOLO with Pictures"))
    parser.add_argument("--output", type=Path, default=Path("data/yolo_giz"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    images = {path.stem: path for path in (args.source / "images").iterdir() if path.is_file()}
    labels = {path.stem: path for path in (args.source / "labels").iterdir() if path.is_file()}
    pairs = sorted((images[stem], labels[stem]) for stem in images.keys() & labels.keys())
    if not pairs:
        raise SystemExit("No matching GIZ image/label pairs found.")
    random.Random(args.seed).shuffle(pairs)
    boundaries = {"train": int(len(pairs) * 0.8), "val": int(len(pairs) * 0.9)}
    for split, subset in (("train", pairs[:boundaries["train"]]), ("val", pairs[boundaries["train"]:boundaries["val"]]), ("test", pairs[boundaries["val"]:])):
        image_dir = args.output / "images" / split
        label_dir = args.output / "labels" / split
        image_dir.mkdir(parents=True, exist_ok=True)
        label_dir.mkdir(parents=True, exist_ok=True)
        for image, label in subset:
            shutil.copy2(image, image_dir / image.name)
            shutil.copy2(label, label_dir / label.name)
    classes = [line.strip() for line in (args.source / "classes.txt").read_text(encoding="utf-8").splitlines() if line.strip()]
    yaml = f"path: '{args.output.resolve().as_posix()}'\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n" + "\n".join(f"  {index}: {name}" for index, name in enumerate(classes)) + "\n"
    (args.output / "data.yaml").write_text(yaml, encoding="utf-8")
    print(f"Prepared {len(pairs)} image/label pairs in {args.output} ({boundaries['train']} train, {boundaries['val'] - boundaries['train']} val, {len(pairs) - boundaries['val']} test).")


if __name__ == "__main__":
    main()
