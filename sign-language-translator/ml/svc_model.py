from pathlib import Path
from tempfile import NamedTemporaryFile

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

PROJECT_DIR = Path(__file__).resolve().parent.parent

from backend.inference import MODEL_PATH
from backend.preprocessing import build_features

DATA_DIR = PROJECT_DIR / "data"

DATA_PATHS = {
    "ASL": DATA_DIR / "landmarks_xyz.csv",
    "RSL": DATA_DIR / "rsl_landmarks_xyz.csv"
}


def main():
    language = input("Выберите язык (ASL/RSL): ").strip().upper()

    if language not in DATA_PATHS:
        raise ValueError("Неизвестный язык")

    data_path = DATA_PATHS[language]

    MODEL_PATH = (
        PROJECT_DIR / "models" / language.lower() / "svc.joblib"
    )

    df = pd.read_csv(data_path)

    train_df = df[df["session_id"] == "session_01"]
    validation_df = df[df["session_id"] == "session_02"]

    X_train = build_features(train_df)
    y_train = train_df["label"]

    X_validation = build_features(validation_df)
    y_validation = validation_df["label"]
    if language == "RSL":
        model = SVC(
            C=1,
            kernel="linear"
        )
    else:
        model = make_pipeline(
            StandardScaler(),
            SVC(C=100, kernel="rbf", gamma="scale")
        )

    model.fit(X_train, y_train)
    print("Train accuracy:", model.score(X_train, y_train))
    print("Validation accuracy:", model.score(X_validation, y_validation))
    y_pred = model.predict(X_validation)

    print("Accuracy:", accuracy_score(y_validation, y_pred))
    print(classification_report(y_validation, y_pred, zero_division=0))

    print("Порядок классов:", model.classes_)
    print(confusion_matrix(
        y_validation,
        y_pred,
        labels=model.classes_,
    ))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=MODEL_PATH.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        joblib.dump(model, temporary_path)
        temporary_path.replace(MODEL_PATH)
    finally:
        temporary_path.unlink(missing_ok=True)
    print("Модель сохранена:", MODEL_PATH)


if __name__ == "__main__":
    main()
