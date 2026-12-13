"""Validate SVC on a held-out session, then fit the site classifier."""
import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from backend.alphabets import ALPHABET, MOTION, Language
from backend.collector import DATA_PATHS
from backend.preprocessing import build_features

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def model_path(language: Language) -> Path:
    return MODELS_DIR / language.lower() / "svc-site.joblib"


def fit_svc(language: Language, samples: pd.DataFrame):
    expected = set(ALPHABET[language]) - set(MOTION[language])
    if set(samples["label"]) != expected:
        raise ValueError(f"{language}: проверь набор статических букв в CSV")
    if language == "RSL":
        model = SVC(C=1, kernel="linear")
    else:
        model = make_pipeline(StandardScaler(), SVC(C=100, kernel="rbf", gamma="scale"))
    return model.fit(build_features(samples), samples["label"])


def train_site_model(language: Language, *, report: bool = False):
    df = pd.read_csv(DATA_PATHS[language])
    if report:
        train = df[df.session_id == "session_01"]
        validation = df[df.session_id == "session_02"]
        model = fit_svc(language, train)
        predicted = model.predict(build_features(validation))
        print(language, "session_01 → session_02")
        print("Validation accuracy:", accuracy_score(validation.label, predicted))
        print(classification_report(validation.label, predicted, zero_division=0))
        print("Порядок классов:", model.classes_)
        print(confusion_matrix(validation.label, predicted, labels=model.classes_))

    # Only the deployment model sees both sessions. Never report its training
    # score as validation accuracy.
    return fit_svc(language, df[df.session_id.isin(["session_01", "session_02"])])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("language", type=str.upper, choices=[*ALPHABET, "ALL"],
                        default="ALL", nargs="?")
    args = parser.parse_args()
    for language in ALPHABET if args.language == "ALL" else [args.language]:
        model = train_site_model(language, report=True)
        path = model_path(language)
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
            temporary_path = Path(temporary.name)
        try:
            joblib.dump(model, temporary_path)
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
        print("Модель сайта по обеим сессиям сохранена:", path)


if __name__ == "__main__":
    main()
