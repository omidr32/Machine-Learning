from contextlib import asynccontextmanager
import math
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict

from .config import CLASS_LABELS, MODEL_PATH
from .modeling import get_model, predict_answers
from .questions import BINARY_COLUMNS, get_dataset, get_feature_names, get_questions


@asynccontextmanager
async def lifespan(app: FastAPI):
    # The model is trained from the original CSV only when the saved artifact
    # does not exist. It is then reused for subsequent requests.
    get_model()
    yield


app = FastAPI(
    title="Mental Health Risk Dataset — Soft Voting API",
    description="University-project inference API. Predictions are not clinical assessments.",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answers: dict[str, Any]


def validate_answers(answers: dict[str, Any]) -> dict:
    expected = set(get_feature_names())
    received = set(answers)
    missing = sorted(expected - received)
    extra = sorted(received - expected)
    if missing or extra:
        details = []
        if missing:
            details.append("پاسخ این فیلدها ارسال نشده است: " + ", ".join(missing))
        if extra:
            details.append("فیلدهای ناشناخته ارسال شده‌اند: " + ", ".join(extra))
        raise HTTPException(status_code=422, detail="؛ ".join(details))

    df = get_dataset()
    cleaned = {}
    for key in get_feature_names():
        value = answers[key]
        sample = df[key]
        if sample.dtype == "object":
            valid = [str(x) for x in sample.dropna().unique().tolist()]
            text_value = str(value)
            if text_value not in valid:
                raise HTTPException(status_code=422, detail=f"مقدار فیلد {key} معتبر نیست.")
            cleaned[key] = text_value
        elif key in BINARY_COLUMNS:
            try:
                numeric_value = float(value)
            except (TypeError, ValueError):
                raise HTTPException(status_code=422, detail=f"فیلد {key} باید بله یا خیر باشد.")
            if not math.isfinite(numeric_value) or numeric_value not in (0.0, 1.0):
                raise HTTPException(status_code=422, detail=f"مقدار فیلد {key} باید ۰ یا ۱ باشد.")
            cleaned[key] = int(numeric_value)
        else:
            try:
                number = float(value)
            except (TypeError, ValueError):
                raise HTTPException(status_code=422, detail=f"فیلد {key} باید عددی باشد.")
            if not math.isfinite(number):
                raise HTTPException(status_code=422, detail=f"مقدار فیلد {key} معتبر نیست.")
            minimum, maximum = float(sample.min()), float(sample.max())
            integer = sample.dtype.kind in "iu"
            if number < minimum or number > maximum:
                raise HTTPException(status_code=422, detail=f"مقدار {key} باید بین {minimum:g} و {maximum:g} باشد.")
            if integer and not number.is_integer():
                raise HTTPException(status_code=422, detail=f"فیلد {key} باید عدد صحیح باشد.")
            if integer:
                cleaned[key] = int(number)
            else:
                # Dataset decimal inputs are stored to one decimal place.
                if abs(number * 10 - round(number * 10)) > 1e-7:
                    raise HTTPException(status_code=422, detail=f"فیلد {key} باید با گام ۰٫۱ وارد شود.")
                cleaned[key] = round(number, 1)

    if "age" in cleaned and cleaned["age"] < 18:
        raise HTTPException(status_code=422, detail="این نسخه بر اساس داده‌های افراد ۱۸ تا ۶۰ سال طراحی شده است.")
    return cleaned


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "model_ready": MODEL_PATH.exists(),
        "model": "Soft Voting",
        "dataset_rows": int(len(get_dataset())),
        "feature_count": len(get_feature_names()),
    }


@app.get("/api/questions")
def questions():
    return {
        "count": len(get_questions()),
        "questions": get_questions(),
        "notice": "مقادیر و بازه‌ها از ستون‌های CSV استخراج شده‌اند.",
    }


@app.post("/api/predict")
def predict(payload: PredictionRequest):
    cleaned = validate_answers(payload.answers)
    try:
        code, scores = predict_answers(cleaned)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="اجرای مدل با خطا روبه‌رو شد.") from exc

    probability_rows = []
    for class_code in sorted(CLASS_LABELS):
        probability_rows.append({
            "code": class_code,
            "label": CLASS_LABELS[class_code]["en"],
            "localized_label": CLASS_LABELS[class_code]["fa"],
            "probability": round(scores.get(class_code, 0.0), 6),
        })

    target_series = get_dataset()["mental_health_risk"]
    class_counts = target_series.value_counts().to_dict()
    class_distribution = []
    for class_code in sorted(CLASS_LABELS):
        count = int(class_counts.get(class_code, 0))
        class_distribution.append({
            "code": class_code,
            "label": CLASS_LABELS[class_code]["en"],
            "localized_label": CLASS_LABELS[class_code]["fa"],
            "count": count,
            "frequency": round(count / len(target_series), 6),
        })

    return {
        "prediction": {
            "code": code,
            "label": CLASS_LABELS[code]["en"],
            "localized_label": CLASS_LABELS[code]["fa"],
        },
        "probabilities": probability_rows,
        "class_distribution": class_distribution,
        "model": {
            "name": "Soft Voting Classifier",
            "weights": {"Decision Tree": 2, "Random Forest": 2, "Logistic Regression": 1},
        },
        "disclaimer": "این خروجی صرفاً پیش‌بینی مدل روی برچسب‌های مجموعه‌داده است و تشخیص یا ارزیابی بالینی محسوب نمی‌شود.",
    }
