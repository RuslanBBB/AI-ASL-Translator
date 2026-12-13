"""Integration checks with a temporary account database and the project's CSVs."""
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from backend.alphabets import ALPHABET, MOTION
from backend.collector import DATA_PATHS
from backend.main import app
from backend.preprocessing import COORDINATE_COLUMNS


def hand(points):
    return [dict(zip("xyz", point)) for point in points]


def motion_clip(letter):
    """Synthetic paths exercise the rules, not their accuracy on real hands."""
    pose = np.zeros((21, 3))
    pose[5:9, 0] = -0.3
    pose[17:, 0] = 0.3
    pose[5:, 1] = -1
    for tip in {
        "Ё": [], "Й": [16, 20], "З": [8], "К": [8, 12], "Ц": [8, 12],
        "Щ": [8, 12, 16], "Ъ": [8], "Ь": [8], "J": [20], "Z": [8],
    }[letter]:
        pose[tip, 1] -= 0.8
    pose[4] = [-1, -0.8, 0]
    clip = []
    for t in np.linspace(0, 1, 25):
        points = pose.copy()
        if letter in "ЁЙ":
            a = 1.2 * t
            points[:, :2] = points[:, :2] @ [[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]
        elif letter in "ЗZ":
            points[:, 0] += np.interp(t, [0, .3, .7, 1], [0, .8, 0, .8])
            points[:, 1] += t
        elif letter == "К":
            points[[8, 12], 1] += .75 * t
        elif letter in "ЦЩ":
            points[:, 1] += t
        elif letter == "J":
            points[:, 1] += np.interp(t, [0, .65, 1], [0, 1, .6])
            points[:, 0] += .6 * t
        else:
            points[:, 0] += t if letter == "Ъ" else -t
        clip.append(hand(.5 + .12 * points))
    return clip


class AlphabetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = cls.enterClassContext(TemporaryDirectory())
        cls.enterClassContext(patch.dict(os.environ, {"ASLT_DB_PATH": str(Path(temp) / "test.db")}))
        cls.client = cls.enterClassContext(TestClient(app))

    def test_static_routing(self):
        for lang, path in DATA_PATHS.items():
            df = pd.read_csv(path)
            samples = df[df.session_id == "session_01"].drop_duplicates("label")
            self.assertEqual(set(samples.label), set(ALPHABET[lang]) - set(MOTION[lang]))
            for _, row in samples.iterrows():
                with self.subTest(lang=lang, letter=row.label):
                    xyz = row[COORDINATE_COLUMNS].to_numpy(dtype=float).reshape(21, 3)
                    payload = {"language": lang, "landmarks": hand(xyz * .1 + .5)}
                    res = self.client.post("/predict", json=payload)
                    self.assertEqual(res.json(), {"label": row.label})
                    if lang == "ASL" and row.label == "A":
                        del payload["language"]
                        self.assertEqual(self.client.post("/predict", json=payload).json(), res.json())

    def test_wrong_inputs(self):
        pose = hand(np.zeros((21, 3)))
        for lang, points in [("RSL", pose), ("ASL", pose[:-1]), ("FR", motion_clip("J")[0])]:
            res = self.client.post("/predict", json={"language": lang, "landmarks": points})
            self.assertEqual(res.status_code, 422)
        for frames in [[pose], [pose] * 41, [pose[:-1]] * 12]:
            res = self.client.post("/predict/motion", json={"language": "RSL", "frames": frames})
            self.assertEqual(res.status_code, 422)

    def test_motion_routing(self):
        for lang, letters in MOTION.items():
            for letter in letters:
                with self.subTest(letter=letter):
                    clip = motion_clip(letter)
                    for frames, label in [(clip, letter), ([clip[0]] * 15, None)]:
                        body = {"language": lang, "frames": frames}
                        self.assertEqual(self.client.post("/predict/motion", json=body).json(), {"label": label})

    def test_progress(self):
        headers = {"X-ASLT-Request": "1"}
        credentials = {"username": "demo", "password": "test-password"}
        self.assertEqual(self.client.post("/api/register", json=credentials, headers=headers).status_code, 201)
        for lang, letters in ALPHABET.items():
            for letter in letters:
                res = self.client.put(f"/api/progress/{letter}?language={lang}",
                                      headers=headers, json={"learned": True})
                self.assertEqual(res.status_code, 204)
        self.assertEqual(self.client.put("/api/progress/A?language=RSL", headers=headers,
                                         json={"learned": False}).status_code, 422)
        self.assertEqual(self.client.put("/api/progress/А?language=RSL", headers=headers,
                                         json={"learned": False}).status_code, 204)
        self.assertEqual(set(self.client.get("/api/progress").json()["learned"]), set(ALPHABET["ASL"]))
        russian = self.client.get("/api/progress?language=RSL").json()["learned"]
        self.assertEqual(set(russian), set(ALPHABET["RSL"]) - {"А"})
