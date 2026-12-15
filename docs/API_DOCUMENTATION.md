# API documentation

FastAPI exposes interactive documentation at `/docs`.

- `GET /api/health`, `/api/ai/status`, `/api/ai/model-info`
- `POST /api/ai/predict` multipart image; returns category, confidence, top predictions, model identity and inference status
- `POST /api/ai/predict` also accepts sampled browser-camera frames; continuous video is not stored by the MVP
- `POST /api/ai/feedback` stores the original and user-confirmed category
- `POST/GET/DELETE /api/assessments` stores and retrieves assessments
- `GET /api/inventory`, `/api/analytics`, `/api/export/csv`
- `GET/POST /api/rates`

Set `WASTELENS_API_KEY` in the server environment to require the same `X-API-Key` header on prediction requests. For production, put the API behind HTTPS, authentication and a rate limiter.
