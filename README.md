# WasteLens AI

WasteLens AI is a local-first e-waste assessment MVP for identification, condition capture, recovery recommendations, inventory and traceability.

## Quick start

On Windows 10/11, run `setup.bat`, then launch `start_all.bat`. The frontend is served by Vite and the FastAPI service runs at `http://localhost:8000`.

The application is deliberately honest about model state. It supports a locally trained WasteLens MobileNetV3 checkpoint, but does not relabel ImageNet predictions as e-waste categories. Until a checkpoint exists, assessments use manual-assisted mode and store that status.

See `docs/INSTALLATION_GUIDE.md`, `docs/AI_MODEL_GUIDE.md` and `BUILD_SUMMARY.md` for implementation and verification details.

The assessment screen also provides a browser-camera sampler for local testing. It is suitable for a controlled single-item station, not yet a full RTSP warehouse-camera fleet.
