# Production readiness checklist

## Implemented in this release

- Browser webcam permission and frame sampling every 2.5 seconds.
- JPEG frames sent to the existing prediction API; no continuous video storage.
- Optional `WASTELENS_API_KEY` / `X-API-Key` protection for prediction requests.
- Source-grouped dataset splits, augmentation, weighted loss, early stopping and held-out evaluation.
- CPU and CUDA device detection with manual fallback when no fine-tuned checkpoint exists.

## Required before commercial launch

- Collect and license representative images from the target collection environment.
- Train, calibrate and independently review the classifier; publish class-wise metrics and unknown-rate.
- Pilot the camera station under real lighting, occlusion, distance and device conditions.
- Add user authentication, roles, tenant isolation, HTTPS, rate limiting and audit logs.
- Move production persistence to PostgreSQL and images to managed/private object storage with retention controls.
- Add RTSP/WebRTC gateway, multi-camera registration, frame queues, tracking and duplicate suppression for warehouse deployments.
- Add monitoring, backups, rollbackable model versions, incident response and security testing.
- Validate rate-card sources, recommendations and regulatory/privacy requirements for each operating region.

The current webcam feature is a controlled single-item station. It is not presented as a completed multi-camera warehouse system or as a substitute for model validation.
