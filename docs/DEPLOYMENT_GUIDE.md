# WasteLens deployment

WasteLens has two deployable parts:

- `frontend/`: Vite web application, suitable for Vercel.
- `backend/`: FastAPI API and model runtime, which must run on a Python host. Vercel should not host the YOLO/PyTorch runtime.

## 1. Push the project to GitHub

Do not commit `data/raw`, `data/yolo_giz`, `*.pt`, `.venv`, databases, or uploads. The repository `.gitignore` already excludes them. Store trained checkpoints in a private artifact store or Git LFS when deploying the backend.

From the repository root:

```powershell
git init
git add .
git commit -m "Build WasteLens e-waste intelligence platform"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/wastelens-ai.git
git push -u origin main
```

If this folder already has a remote, use `git remote -v` and skip `git init`/`git remote add`.

## 2. Deploy the frontend on Vercel

1. Open Vercel and choose **Add New Project**.
2. Import the GitHub repository.
3. Set **Root Directory** to `frontend`.
4. Framework preset: **Vite**.
5. Build command: `npm run build`.
6. Output directory: `dist`.
7. Add this environment variable after the backend is deployed:

```text
VITE_API_URL=https://YOUR-BACKEND-DOMAIN.example.com
```

Redeploy after changing the environment variable. Vite values are baked into the frontend at build time.

## 3. Deploy the backend

Use a Python service such as Render, Railway, Fly.io, or a GPU provider. A Vercel frontend cannot provide the persistent PyTorch/YOLO runtime required by this project.

The repository includes `render.yaml`, so the easiest path is:

1. Open Render and choose **New → Blueprint**.
2. Connect the GitHub repository.
3. Select the repository and apply the blueprint.
4. Add `CORS_ORIGINS` as `*` temporarily for testing, or set it to your final Vercel URL later.
5. Add `API_KEY` if you want API protection.
6. Deploy and copy the generated `onrender.com` URL.

If configuring the service manually, use:

```text
Root directory: repository root
Build command: pip install -r backend/requirements.txt && pip install -r backend/requirements-ai.txt
Start command: python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
Environment variable: PYTHONPATH=backend
```

For a CPU service, install CPU-compatible `torch` and `torchvision` before `ultralytics`. For a real-time production camera workload, use a GPU service instead. Upload `wastelens_mobilenetv3.pt` and `giz_yolo.pt` through the provider's private artifact storage or a release pipeline; do not commit them to normal Git history.

Set backend environment variables:

```text
CORS_ORIGINS=https://YOUR-VERCEL-DOMAIN.vercel.app
API_KEY=generate-a-long-random-secret
```

The backend must expose HTTPS. Phone camera access is blocked by browsers on ordinary HTTP pages, except for localhost.

## 4. Verify the live deployment

Open these URLs:

```text
https://YOUR-BACKEND-DOMAIN.example.com/api/health
https://YOUR-BACKEND-DOMAIN.example.com/api/ai/status
https://YOUR-BACKEND-DOMAIN.example.com/api/ai/detector-status
```

Then open the Vercel URL on the phone, allow camera permission, and test **Live Monitoring**. Use **Image Lab** to upload phone photos and compare classifier output, detector boxes, and scene rejection behavior.

## Production notes

- Do not use SQLite on an ephemeral free service for permanent records; use managed Postgres or persistent storage.
- Add authentication and rate limits before sharing the public URL.
- Keep model files private and versioned separately from source code.
- Test camera permissions, CORS, upload size, latency, and low-confidence rejection on the actual devices you will support.
