# Dataset layout

Place licensed images under `data/images/` and annotate `data/annotations.csv`:

```csv
image_path,label,source_id
images/example.jpg,Smartphone,local-device-001
```

`source_id` keeps images from the same device/source in one split to reduce leakage. The repository intentionally ships no third-party images or fabricated labels.
