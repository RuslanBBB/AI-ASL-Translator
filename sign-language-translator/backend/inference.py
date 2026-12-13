import logging
import pickle
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import InconsistentVersionWarning
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC

from backend.alphabets import ALPHABET, MOTION, Language
from backend.collector import DATA_PATHS
from backend.preprocessing import COORDINATE_COLUMNS, build_features, normalize_landmarks
from backend.schemas import Landmark
from ml.svc_model import model_path, train_site_model


def load_model(language: Language = "ASL") -> Pipeline | SVC:
    # A fresh checkout contains the data, not machine-specific pickle files.
    path = model_path(language)
    if path.is_file() and path.stat().st_mtime >= DATA_PATHS[language].stat().st_mtime:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", InconsistentVersionWarning)
                model = joblib.load(path)
            expected = set(ALPHABET[language]) - set(MOTION[language])
            if set(model.classes_) == expected and model.n_features_in_ == 70:
                return model
        except (InconsistentVersionWarning, ValueError, EOFError, AttributeError, pickle.UnpicklingError):
            logging.warning("Ignoring incompatible model %s", path)
    return train_site_model(language)


def predict_label(model: Pipeline | SVC, landmarks: list[Landmark]) -> str:
    coordinates = normalize_landmarks(landmarks)
    if coordinates is None or not np.isfinite(coordinates).all():
        raise ValueError("Hand landmarks cannot be normalized.")

    frame = pd.DataFrame([coordinates], columns=COORDINATE_COLUMNS)
    with np.errstate(over="ignore", invalid="ignore"):
        features = build_features(frame)
    if not np.isfinite(features.to_numpy()).all():
        raise ValueError("Hand landmarks produced non-finite features.")

    return str(model.predict(features)[0])
