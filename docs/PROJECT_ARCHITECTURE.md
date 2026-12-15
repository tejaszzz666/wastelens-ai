# Project architecture

The React/Vite frontend calls the FastAPI REST service. FastAPI validates requests, stores records in SQLite through SQLAlchemy, and delegates image work to `backend/ai/model_service.py`. Uploaded images remain on local disk. The model service only performs genuine e-waste inference when a WasteLens-specific MobileNetV3 checkpoint is present.

The architecture has three AI stages: a pretrained backbone as an initialization, supervised fine-tuning on licensed e-waste images, and future specialised detectors for components and condition. Manual assessment remains a first-class path.
