from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import VotingClassifier
from sklearn.pipeline import Pipeline

from backend.preprocessing import COORDINATE_COLUMNS, build_features, normalize_landmarks
from backend.schemas import Landmark

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
ENSEMBLE_MODEL_PATH = MODELS_DIR / "ensemble.joblib"
SVC_MODEL_PATH = MODELS_DIR / "svc.joblib"


def load_model() -> VotingClassifier | Pipeline:
    for path in (ENSEMBLE_MODEL_PATH, SVC_MODEL_PATH):
        try:
            return joblib.load(path)
        except FileNotFoundError:
            continue
    raise RuntimeError(
        "No trained model found. Run python -m ml.ensemble_model from sign-language-translator."
    )


def predict_label(model: VotingClassifier | Pipeline, landmarks: list[Landmark]) -> str:
    coordinates = normalize_landmarks(landmarks)
    if coordinates is None or not np.isfinite(coordinates).all():
        raise ValueError("Hand landmarks cannot be normalized.")

    frame = pd.DataFrame([coordinates], columns=COORDINATE_COLUMNS)
    with np.errstate(over="ignore", invalid="ignore"):
        features = build_features(frame)
    if not np.isfinite(features.to_numpy()).all():
        raise ValueError("Hand landmarks produced non-finite features.")

    return str(model.predict(features)[0])
