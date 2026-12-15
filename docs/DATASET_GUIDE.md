# Dataset guide

Use only images whose licence and provenance are recorded. Put images under `data/images/` and create `data/annotations.csv` with `image_path,label,source_id`. Valid labels are the taxonomy in `backend/ai/taxonomy.py`. Run `python -m ai.dataset.validate data/annotations.csv --root data` from the repository root with `PYTHONPATH=backend`.

The validator checks labels, image integrity and exact duplicates. Source grouping should be used when creating train/validation/test splits to prevent leakage.
