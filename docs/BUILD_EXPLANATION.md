# Build explanation

`backend/app/main.py` exposes health, AI, assessments, inventory, analytics, rates and CSV routes. `models.py` defines durable SQLite entities. `assessment_engine.py` makes transparent recommendation decisions from user-entered fields. `backend/ai/model_service.py` detects hardware and loads only a local fine-tuned checkpoint. `frontend/src/main.tsx` provides the dashboard and assessment flow; `styles.css` provides the dark graphite and emerald visual system.

The training and evaluation entry points intentionally stop short of claiming metrics when no labelled data exists. This is a product safety feature, not a missing demo result.
