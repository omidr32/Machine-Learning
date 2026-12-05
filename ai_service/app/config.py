from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
ML_PROJECT_DIR = ROOT_DIR / "ml_project"
DATASET_PATH = ML_PROJECT_DIR / "data" / "mental_health_risk_dataset.csv"
MODEL_DIR = Path(__file__).resolve().parents[1] / "models"
MODEL_PATH = MODEL_DIR / "soft_voting_model.joblib"

CLASS_LABELS = {
    0: {"en": "Low Risk", "fa": "ریسک پایین"},
    1: {"en": "Moderate Risk", "fa": "ریسک متوسط"},
    2: {"en": "High Risk", "fa": "ریسک بالا"},
}
