import csv
import io
import secrets
import threading
from pathlib import Path
from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session
from .assessment_engine import recommend
from .config import settings
from .database import get_db, init_db
from .models import Assessment, Component, Feedback, RateCard
from .schemas import AssessmentIn, FeedbackIn, RateCardIn, assessment_dict
from ai.model_service import ModelService
from ai.detector_service import DetectorService
from ai.preprocessing import ALLOWED_TYPES


app = FastAPI(title="WasteLens AI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_list, allow_origin_regex=r"https://.*\.vercel\.app", allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
# Prefer the lightweight ONNX files when present; fall back to PyTorch otherwise.
if all((settings.model_dir / name).exists() for name in ("wastelens_mobilenetv3.onnx", "giz_yolo.onnx")):
    from ai.onnx_service import OnnxDetectorService as DetectorService, OnnxModelService as ModelService
model_service = ModelService(settings.model_dir, settings.ai_confidence_threshold)
detector_service = DetectorService(settings.model_dir)
init_db()
inference_lock = threading.Lock()


def run_locked(predict_fn, data: bytes):
    # One inference at a time keeps memory use flat on small instances.
    with inference_lock:
        return predict_fn(data)


def require_api_key(x_api_key: str | None = Header(default=None)):
    if settings.api_key and x_api_key != settings.api_key:
        raise HTTPException(401, "Invalid API key.")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "WasteLens AI", "version": app.version}


@app.get("/api/ai/status")
def ai_status():
    return model_service.get_model_status()


@app.get("/api/ai/model-info")
def model_info():
    return {**model_service.get_model_info(), "detector": detector_service.get_status()}


@app.get("/api/ai/detector-status")
def detector_status():
    return detector_service.get_status()


@app.post("/api/ai/predict")
async def predict(file: UploadFile = File(...), _: None = Depends(require_api_key)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(415, "Only JPG, PNG and WEBP images are supported.")
    data = await file.read()
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(413, "Image exceeds the 10 MB upload limit.")
    try:
        return await run_in_threadpool(run_locked, model_service.predict, data)
    except Exception as exc:
        return {"category": "Unknown / unsupported", "confidence": None, "top_predictions": [], "model_name": "Manual assessment",
                "model_version": "n/a", "inference_status": "error", "is_genuine_model_inference": False,
                "message": str(exc)}


@app.post("/api/ai/detect")
async def detect(file: UploadFile = File(...), _: None = Depends(require_api_key)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(415, "Only JPG, PNG and WEBP images are supported.")
    data = await file.read()
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(413, "Image exceeds the 10 MB upload limit.")
    try:
        result = await run_in_threadpool(run_locked, detector_service.predict, data)
        if not result.get("blocked_reason"):
            result["primary_classification"] = await run_in_threadpool(run_locked, model_service.predict, data)
        return result
    except Exception as exc:
        return {
            "detections": [],
            "inference_status": "error",
            "message": f"Detector inference failed: {exc}",
            "available": False,
            "status": "error",
            "model_name": "WasteLens GIZ YOLO",
            "model_version": "unavailable",
        }


@app.post("/api/ai/feedback")
def feedback(payload: FeedbackIn, db: Session = Depends(get_db)):
    record = Feedback(**payload.model_dump())
    db.add(record)
    if payload.assessment_id:
        item = db.get(Assessment, payload.assessment_id)
        if item:
            item.user_confirmed_category = payload.confirmed_category
            item.category = payload.confirmed_category
    db.commit()
    return {"status": "recorded"}


@app.post("/api/assessments", status_code=status.HTTP_201_CREATED)
async def create_assessment(category: str = Form("Unknown"), condition: str = Form("Unknown"), brand: str | None = Form(None), model: str | None = Form(None), age_years: float | None = Form(None), weight_kg: float | None = Form(None), operational_status: str | None = Form(None), notes: str | None = Form(None), file: UploadFile | None = File(default=None), db: Session = Depends(get_db)):
    payload = AssessmentIn(category=category, condition=condition, brand=brand, model=model, age_years=age_years, weight_kg=weight_kg, operational_status=operational_status, notes=notes)
    image_path = None
    prediction = {"category": "Unknown", "confidence": None, "model_name": "Manual assessment", "model_version": "n/a", "inference_status": "manual"}
    if file:
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(415, "Unsupported image type.")
        data = await file.read()
        if len(data) > settings.max_upload_bytes:
            raise HTTPException(413, "Image exceeds the 10 MB upload limit.")
        safe_name = f"{secrets.token_hex(8)}{Path(file.filename or 'image.jpg').suffix.lower()}"
        (settings.upload_dir / safe_name).write_bytes(data)
        image_path = safe_name
        try:
            prediction = model_service.predict(data)
        except Exception:
            pass
    chosen_category = payload.category if payload.category != "Unknown" else prediction["category"]
    rec, reason = recommend(payload.condition, payload.operational_status, payload.age_years)
    item = Assessment(item_id=f"WL-{secrets.token_hex(4).upper()}", image_path=image_path, category=chosen_category,
                      ai_prediction=prediction["category"], confidence=prediction.get("confidence"),
                      model_name=prediction["model_name"], model_version=prediction["model_version"],
                      inference_status=prediction["inference_status"], recommendation=payload.recommendation or rec,
                      recommendation_reason=reason, **payload.model_dump(exclude={"category", "recommendation", "components"}))
    item.components = [Component(name=c.name, status=c.status) for c in payload.components]
    db.add(item); db.commit(); db.refresh(item)
    return assessment_dict(item)


@app.get("/api/assessments")
def list_assessments(db: Session = Depends(get_db)):
    return [assessment_dict(item) for item in db.query(Assessment).order_by(Assessment.created_at.desc()).all()]


@app.get("/api/assessments/{assessment_id}")
def get_assessment(assessment_id: int, db: Session = Depends(get_db)):
    item = db.get(Assessment, assessment_id)
    if not item: raise HTTPException(404, "Assessment not found")
    return assessment_dict(item)


@app.delete("/api/assessments/{assessment_id}")
def delete_assessment(assessment_id: int, db: Session = Depends(get_db)):
    item = db.get(Assessment, assessment_id)
    if not item: raise HTTPException(404, "Assessment not found")
    db.delete(item); db.commit(); return {"status": "deleted"}


@app.put("/api/assessments/{assessment_id}")
def update_assessment(assessment_id: int, payload: AssessmentIn, db: Session = Depends(get_db)):
    item = db.get(Assessment, assessment_id)
    if not item: raise HTTPException(404, "Assessment not found")
    values = payload.model_dump(exclude={"components"})
    for key, value in values.items():
        if value is not None: setattr(item, key, value)
    item.components = [Component(name=c.name, status=c.status) for c in payload.components]
    db.commit(); db.refresh(item); return assessment_dict(item)


@app.get("/api/inventory")
def inventory(db: Session = Depends(get_db)):
    return list_assessments(db)


@app.post("/api/inventory", status_code=201)
def add_inventory(payload: AssessmentIn, db: Session = Depends(get_db)):
    rec, reason = recommend(payload.condition, payload.operational_status, payload.age_years)
    item = Assessment(item_id=f"WL-{secrets.token_hex(4).upper()}", category=payload.category, ai_prediction="Unknown",
                      model_name="Manual assessment", model_version="n/a", inference_status="manual",
                      recommendation=payload.recommendation or rec, recommendation_reason=reason,
                      **payload.model_dump(exclude={"category", "recommendation", "components"}))
    item.components = [Component(name=c.name, status=c.status) for c in payload.components]
    db.add(item); db.commit(); db.refresh(item); return assessment_dict(item)


@app.put("/api/inventory/{item_id}")
def update_inventory(item_id: int, payload: AssessmentIn, db: Session = Depends(get_db)):
    return update_assessment(item_id, payload, db)


@app.delete("/api/inventory/{item_id}")
def delete_inventory(item_id: int, db: Session = Depends(get_db)):
    return delete_assessment(item_id, db)


@app.get("/api/analytics")
def analytics(db: Session = Depends(get_db)):
    items = db.query(Assessment).all()
    by_category = {}
    by_condition = {}
    for item in items:
        by_category[item.category] = by_category.get(item.category, 0) + 1
        by_condition[item.condition] = by_condition.get(item.condition, 0) + 1
    return {"total_assessed": len(items), "total_weight_kg": sum(i.weight_kg or 0 for i in items),
            "reusable": sum(i.recommendation == "Reuse" for i in items), "repairable": sum(i.recommendation == "Repair" for i in items),
            "recycling": sum(i.recommendation == "Authorised recycling" for i in items), "by_category": by_category, "by_condition": by_condition}


@app.get("/api/export/csv")
def export_csv(db: Session = Depends(get_db)):
    output = io.StringIO(); writer = csv.writer(output)
    writer.writerow(["item_id", "category", "condition", "weight_kg", "recommendation", "ai_prediction", "user_confirmed_category", "created_at"])
    for item in db.query(Assessment).order_by(Assessment.created_at.desc()).all():
        writer.writerow([item.item_id, item.category, item.condition, item.weight_kg, item.recommendation, item.ai_prediction, item.user_confirmed_category, item.created_at.isoformat()])
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=wastelens-assessments.csv"})


@app.get("/api/reports/{assessment_id}/pdf")
def assessment_pdf(assessment_id: int, db: Session = Depends(get_db)):
    item = db.get(Assessment, assessment_id)
    if not item: raise HTTPException(404, "Assessment not found")
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen.canvas import Canvas
    except ImportError:
        raise HTTPException(503, "ReportLab is not installed in the active Python environment.")
    stream = io.BytesIO(); canvas = Canvas(stream, pagesize=A4)
    canvas.setTitle(f"WasteLens assessment {item.item_id}"); canvas.setFont("Helvetica-Bold", 20); canvas.drawString(54, 780, "WasteLens AI assessment")
    canvas.setFont("Helvetica", 11); y = 745
    for label, value in [("Assessment ID", item.item_id), ("Category", item.category), ("AI prediction", item.ai_prediction), ("Model", f"{item.model_name} / {item.model_version}"), ("Condition", item.condition), ("Recommendation", item.recommendation), ("Reason", item.recommendation_reason), ("Weight", f"{item.weight_kg or 'Not provided'} kg"), ("Disclaimer", "Confidence is not accuracy. Physical condition is not automatically detected from a normal photo.")]:
        canvas.setFont("Helvetica-Bold", 10); canvas.drawString(54, y, f"{label}:"); canvas.setFont("Helvetica", 10); canvas.drawString(150, y, str(value)[:105]); y -= 24
    canvas.save(); return Response(stream.getvalue(), media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename={item.item_id}.pdf"})


@app.get("/api/rates")
def rates(db: Session = Depends(get_db)):
    return [{"id": r.id, "material": r.material, "category": r.category, "unit": r.unit, "rate": r.rate, "currency": r.currency, "source": r.source} for r in db.query(RateCard).all()]


@app.post("/api/rates", status_code=201)
def add_rate(payload: RateCardIn, db: Session = Depends(get_db)):
    rate = RateCard(**payload.model_dump()); db.add(rate); db.commit(); db.refresh(rate); return rate
