from datetime import datetime
from pydantic import BaseModel, Field
from typing import Any


class ComponentIn(BaseModel):
    name: str
    status: str = "Unknown"


class AssessmentIn(BaseModel):
    category: str = "Unknown"
    condition: str = "Unknown"
    brand: str | None = None
    model: str | None = None
    age_years: float | None = Field(default=None, ge=0, le=100)
    weight_kg: float | None = Field(default=None, ge=0, le=10000)
    operational_status: str | None = None
    notes: str | None = None
    recommendation: str | None = None
    components: list[ComponentIn] = []


class FeedbackIn(BaseModel):
    assessment_id: int | None = None
    original_prediction: str
    confirmed_category: str


class RateCardIn(BaseModel):
    material: str
    category: str
    unit: str = "kg"
    rate: float = Field(ge=0)
    currency: str = "INR"
    source: str = "User supplied"


def assessment_dict(item: Any) -> dict:
    return {"id": item.id, "item_id": item.item_id, "category": item.category, "ai_prediction": item.ai_prediction,
            "user_confirmed_category": item.user_confirmed_category, "confidence": item.confidence,
            "model_name": item.model_name, "model_version": item.model_version,
            "inference_status": item.inference_status, "condition": item.condition, "brand": item.brand,
            "model": item.model, "age_years": item.age_years, "weight_kg": item.weight_kg,
            "operational_status": item.operational_status, "recommendation": item.recommendation,
            "recommendation_reason": item.recommendation_reason, "estimated_value": item.estimated_value,
            "notes": item.notes, "image_path": item.image_path, "created_at": item.created_at.isoformat(),
            "components": [{"name": c.name, "status": c.status} for c in item.components]}
