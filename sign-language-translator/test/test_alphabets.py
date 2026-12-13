"""API integration with the user's saved RSL classifier and isolated accounts."""
import os
import shutil
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

import backend.inference as inference
from backend.alphabets import ALPHABET
from backend.main import app
from backend.preprocessing import COORDINATE_COLUMNS, build_features

PROJECT_DIR = Path(__file__).resolve().parent.parent


def raw_hand(row):
    # The collector and API must agree after translating and scaling a hand.
    xyz = row[COORDINATE_COLUMNS].to_numpy(dtype=float).reshape(21, 3) * .1 + .5
    return [dict(zip("xyz", point)) for point in xyz]


class AlphabetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.enterClassContext(patch.dict(os.environ, {"ASLT_DB_PATH": str(temp / "account.db")}))
        cls.enterClassContext(patch.object(inference, "MODELS_DIR", temp / "models"))
        cls.enterClassContext(patch.object(inference, "MODEL_PATH", temp / "legacy.joblib"))
        rsl_path = inference.MODELS_DIR / "rsl" / "svc.joblib"
        rsl_path.parent.mkdir(parents=True)
        shutil.copyfile(PROJECT_DIR / "models/rsl/svc.joblib", rsl_path)
        cls.rsl = joblib.load(rsl_path)
        cls.rsl_samples = pd.read_csv(PROJECT_DIR / "data/rsl_landmarks_xyz.csv")
        asl_samples = pd.read_csv(PROJECT_DIR / "data/landmarks_xyz.csv")
        train = asl_samples[asl_samples.session_id == "session_01"]
        asl = make_pipeline(StandardScaler(), SVC(C=100, kernel="rbf", gamma="scale"))
        asl.fit(build_features(train), train.label)
        asl_path = inference.MODELS_DIR / "asl/svc.joblib"
        asl_path.parent.mkdir()
        joblib.dump(asl, asl_path)
        cls.asl = asl
        cls.asl_samples = asl_samples
        cls.client = cls.enterClassContext(TestClient(app))

    def test_api_matches_saved_models(self):
        for lang, samples, model in [
            ("RSL", self.rsl_samples, self.rsl),
            ("ASL", self.asl_samples, self.asl),
        ]:
            # One example per class and an entire held-out session. This tests
            # transport and preprocessing, not model accuracy.
            samples = pd.concat([
                samples[samples.session_id == "session_01"].drop_duplicates("label"),
                samples[samples.session_id == "session_02"],
            ])
            expected = model.predict(build_features(samples))
            for (_, row), letter in zip(samples.iterrows(), expected, strict=True):
                res = self.client.post("/predict", json={"language": lang, "landmarks": raw_hand(row)})
                self.assertEqual(res.status_code, 200, res.text)
                self.assertEqual(res.json(), {"label": str(letter)})
                self.assertIn(res.json()["label"], ALPHABET[lang])

    def test_concurrent_languages(self):
        def predict(lang):
            samples = self.rsl_samples if lang == "RSL" else self.asl_samples
            res = self.client.post("/predict", json={"language": lang, "landmarks": raw_hand(samples.iloc[0])})
            return lang, res.json()["label"]
        with ThreadPoolExecutor(4) as pool:
            for lang, label in pool.map(predict, ["RSL", "ASL"] * 8):
                self.assertIn(label, ALPHABET[lang])

    def test_missing_model_does_not_disable_other_language(self):
        available = self.client.app.state.models.pop("ASL")
        self.client.app.state.model_errors["ASL"] = "Модель ASL не найдена."
        try:
            self.assertEqual(self.client.get("/api/recognition?language=RSL").json()["labels"],
                             list(self.rsl.classes_))
            response = self.client.post("/predict", json={
                "language": "ASL", "landmarks": raw_hand(self.asl_samples.iloc[0])})
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.json()["detail"], "Модель ASL не найдена.")
        finally:
            self.client.app.state.models["ASL"] = available
            del self.client.app.state.model_errors["ASL"]

    def test_validation_and_removed_endpoint(self):
        hand = raw_hand(self.rsl_samples.iloc[0])
        for language, points in [("FR", hand), ("RSL", hand[:-1]), ("RSL", [hand[0]] * 21)]:
            response = self.client.post("/predict", json={"language": language, "landmarks": points})
            self.assertEqual(response.status_code, 422)
        self.assertIn(self.client.post("/predict/motion", json={}).status_code, (404, 405))

    def test_progress(self):
        headers = {"X-ASLT-Request": "1"}
        credentials = {"username": "demo", "password": "test-password"}
        self.assertEqual(self.client.post("/api/register", json=credentials, headers=headers).status_code, 201)
        for lang, letters in ALPHABET.items():
            for letter in letters:
                res = self.client.put(f"/api/progress/{letter}?language={lang}",
                                      headers=headers, json={"learned": True})
                self.assertEqual(res.status_code, 204)
        self.assertEqual(set(self.client.get("/api/progress").json()["learned"]), set(ALPHABET["ASL"]))
        self.assertEqual(set(self.client.get("/api/progress?language=RSL").json()["learned"]), set(ALPHABET["RSL"]))
        self.assertEqual(self.client.put("/api/progress/A?language=RSL", headers=headers,
                                         json={"learned": False}).status_code, 422)
