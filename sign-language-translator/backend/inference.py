from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

from backend.preprocessing import COORDINATE_COLUMNS, build_features, normalize_landmarks
from backend.schemas import Landmark

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "svc.joblib"


def load_model() -> Pipeline:
    try:
        return joblib.load(MODEL_PATH)
    except FileNotFoundError as error:
        raise RuntimeError(
            "SVC model is missing. Run python -m ml.svc_model from sign-language-translator."
        ) from error


def predict_label(model: Pipeline, landmarks: list[Landmark]) -> str:
    coordinates = normalize_landmarks(landmarks)
    if coordinates is None or not np.isfinite(coordinates).all():
        raise ValueError("Hand landmarks cannot be normalized.")

    frame = pd.DataFrame([coordinates], columns=COORDINATE_COLUMNS)
    with np.errstate(over="ignore", invalid="ignore"):
        features = build_features(frame)
    if not np.isfinite(features.to_numpy()).all():
        raise ValueError("Hand landmarks produced non-finite features.")

    return str(model.predict(features)[0])
