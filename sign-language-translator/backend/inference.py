from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC

from backend.alphabets import ALPHABET, Language
from backend.preprocessing import COORDINATE_COLUMNS, build_features, normalize_landmarks
from backend.schemas import Landmark

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
# Kept for the existing import in the user's training script.
MODEL_PATH = MODELS_DIR / "svc.joblib"


def load_model(language: Language = "ASL") -> Pipeline | SVC:
    path = MODELS_DIR / language.lower() / "svc.joblib"
    if language == "ASL" and not path.is_file():
        path = MODEL_PATH
    if not path.is_file():
        raise RuntimeError(
            f"Модель {language} не найдена. Запусти python -m ml.svc_model, "
            f"выбери {language} и перезапусти сервер."
        )
    try:
        # Only trusted local models saved by the project's training script.
        model = joblib.load(path)
        labels = {str(label) for label in model.classes_}
        if (model.n_features_in_ != 70 or not labels
                or not labels <= set(ALPHABET[language])):
            raise ValueError("Набор классов или признаков не соответствует языку.")
        probe = pd.DataFrame([[0.0] * 63], columns=COORDINATE_COLUMNS)
        model.predict(build_features(probe))
    except Exception as error:
        raise RuntimeError(
            f"Не удалось загрузить модель {language}. Запусти python -m ml.svc_model, "
            f"выбери {language} и перезапусти сервер."
        ) from error
    return model


def predict_label(model: Pipeline | SVC, landmarks: list[Landmark]) -> str:
    coordinates = normalize_landmarks(landmarks)
    if coordinates is None or not np.isfinite(coordinates).all():
        raise ValueError("Кисть не видна целиком. Покажи руку перед камерой.")

    frame = pd.DataFrame([coordinates], columns=COORDINATE_COLUMNS)
    with np.errstate(over="ignore", invalid="ignore"):
        features = build_features(frame)
    if not np.isfinite(features.to_numpy()).all():
        raise ValueError("Не удалось определить положение кисти. Покажи руку ещё раз.")

    return str(model.predict(features)[0])
