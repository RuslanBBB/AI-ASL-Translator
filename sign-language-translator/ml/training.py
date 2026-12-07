from pathlib import Path
from tempfile import NamedTemporaryFile

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from backend.preprocessing import COORDINATE_COLUMNS, build_features

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "landmarks_xyz.csv"
RANDOM_STATE = 42


def load_split():
    dataset = pd.read_csv(DATA_PATH)
    train = dataset.loc[dataset["session_id"] == "session_01"]
    test = dataset.loc[dataset["session_id"] == "session_02"]
    if train.empty or test.empty:
        raise ValueError("Для сравнения нужны данные session_01 и session_02.")

    return build_features(train), train["label"], build_features(test), test["label"]


def make_knn():
    # Keep KNN's original 63 coordinates while sharing the ensemble's input.
    coordinates = ColumnTransformer([("coordinates", "passthrough", COORDINATE_COLUMNS)])
    return make_pipeline(coordinates, KNeighborsClassifier(n_neighbors=5))


def make_svc():
    return make_pipeline(StandardScaler(), SVC(C=100, kernel="rbf", gamma="scale"))


def make_random_forest():
    return RandomForestClassifier(
        n_estimators=200,
        criterion="gini",
        max_features="sqrt",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )


def print_report(expected, predicted, labels):
    print(f"Accuracy: {accuracy_score(expected, predicted):.4f}")
    print(f"Macro F1: {f1_score(expected, predicted, average='macro', zero_division=0):.4f}")
    print(classification_report(expected, predicted, zero_division=0))
    print("Порядок классов:", labels)
    print(confusion_matrix(expected, predicted, labels=labels))


def save_model(model, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        joblib.dump(model, temporary_path)
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)
    print("Модель сохранена:", path)
