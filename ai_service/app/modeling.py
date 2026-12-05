import sys
import threading
from pathlib import Path

import joblib
import pandas as pd

from .config import ML_PROJECT_DIR, DATASET_PATH, MODEL_DIR, MODEL_PATH
from .questions import get_feature_names

_lock = threading.Lock()
_cached_model = None


def train_and_save_model():
    """Train the exact weighted Soft Voting structure used by the source project."""
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    ml_path = str(ML_PROJECT_DIR)
    if ml_path not in sys.path:
        sys.path.insert(0, ml_path)

    from classes.PreProcessing import PreProcessingModel
    from classes.VotingClassifier import VotingClassifierModel

    data = PreProcessingModel(dataset_path=DATASET_PATH)
    voting_model = VotingClassifierModel(
        preprocessor=data.preprocessor,
        target_names=data.target_names,
        output_dir=str(MODEL_DIR),
        voting="soft",
    )
    voting_model.train(data.X_train, data.y_train)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(voting_model.model, MODEL_PATH)
    return voting_model.model


def get_model(force_retrain: bool = False):
    global _cached_model
    with _lock:
        if _cached_model is not None and not force_retrain:
            return _cached_model
        if MODEL_PATH.exists() and not force_retrain:
            _cached_model = joblib.load(MODEL_PATH)
        else:
            _cached_model = train_and_save_model()
        return _cached_model


def predict_answers(answers: dict):
    model = get_model()
    columns = get_feature_names()
    row = pd.DataFrame([{name: answers[name] for name in columns}], columns=columns)

    predicted_code = int(model.predict(row)[0])
    probabilities = model.predict_proba(row)[0]
    classes = [int(value) for value in model.classes_]
    return predicted_code, {
        code: float(probabilities[index])
        for index, code in enumerate(classes)
    }
