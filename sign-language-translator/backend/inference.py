from functools import cache

import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from backend.config import DATA_PATH
from backend.preprocessing import build_features


def train_svc(df):
    train = df[df["session_id"] == "session_01"]
    if train["label"].nunique() < 2:
        raise ValueError("Для обучения нужны хотя бы две буквы в session_01")
    model = make_pipeline(StandardScaler(), SVC(C=100, kernel="rbf"))
    model.fit(build_features(train), train["label"])
    return model


@cache
def get_model():
    return train_svc(pd.read_csv(DATA_PATH))
