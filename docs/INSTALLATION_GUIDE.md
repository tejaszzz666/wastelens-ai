# Installation guide

1. Install Python 3.11+, Node.js 18+ and npm on Windows 10/11.
2. Run `setup.bat` from the project root.
3. Run `start_all.bat` or start the backend and frontend scripts separately.
4. Open the Vite URL shown in the frontend terminal.

For real inference, install compatible PyTorch and torchvision wheels, add a licensed dataset, then run from the repository root:

```powershell
$env:PYTHONPATH="backend"
python -m ai.dataset.validate data/annotations.csv --root data
python -m ai.training.train --annotations data/annotations.csv --root data --pretrained
```

The trainer performs grouped splitting, augmentation, weighted loss, early stopping, checkpoint saving and held-out test evaluation. The New Assessment page includes browser webcam capture: it samples one frame every 2.5 seconds and does not store continuous video. Browser capture requires HTTPS in production; localhost is allowed during development.
