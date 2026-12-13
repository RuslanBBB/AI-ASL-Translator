from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from pathlib import Path
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import numpy as np
from sklearn.metrics import classification_report, accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from pathlib import Path
import joblib


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

DATA_PATHS = {
    "ASL": DATA_DIR / "landmarks_xyz.csv",
    "RSL": DATA_DIR / "rsl_landmarks_xyz.csv"
}

language = input("Выберите язык (ASL/RSL): ").strip().upper()

if language not in DATA_PATHS:
    raise ValueError("Неизвестный язык")

DATA_PATH = DATA_PATHS[language]

df = pd.read_csv(DATA_PATH)

def landmark_distance(df, point_a, point_b):
    return np.sqrt(
        (df[f"x{point_a}"] - df[f"x{point_b}"]) ** 2
        + (df[f"y{point_a}"] - df[f"y{point_b}"]) ** 2
        + (df[f"z{point_a}"] - df[f"z{point_b}"]) ** 2
    )


def finger_straightness(df, mcp, pip, dip, tip):

    direct_distance = landmark_distance(df, mcp, tip)

    finger_length = (
        landmark_distance(df, mcp, pip)
        + landmark_distance(df, pip, dip)
        + landmark_distance(df, dip, tip)
    )

    return direct_distance / (finger_length + 1e-8)


df["index_middle_distance"] = landmark_distance(df, 8, 12)

df["tip_dx"] = df["x8"] - df["x12"]

df["middle_dx"] = df["x7"] - df["x11"]

df["fingers_crossed"] = (
    df["tip_dx"] * df["middle_dx"] < 0
).astype(int)

df["index_straightness"] = finger_straightness(
    df, 5, 6, 7, 8
)

df["middle_straightness"] = finger_straightness(
    df, 9, 10, 11, 12
)

df["pinky_straightness"] = finger_straightness(
    df, 17, 18, 19, 20
)


feature_columns = []

for i in range(21):
    feature_columns.append(f"x{i}")
    feature_columns.append(f"y{i}")
    feature_columns.append(f"z{i}")

feature_columns.extend([
    "index_middle_distance",
    "tip_dx",
    "middle_dx",
    "fingers_crossed",
    "index_straightness",
    "middle_straightness",
    "pinky_straightness"
])


train_df = df[df["session_id"] == "session_01"]

validation_df = df[df["session_id"] == "session_02"]

X_train = train_df[feature_columns]
y_train = train_df["label"]

X_validation = validation_df[feature_columns]
y_validation = validation_df["label"]


model = RandomForestClassifier(
    n_estimators=200,
    criterion="gini",
    max_features="sqrt",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

y_pred = model.predict(X_validation)

print("Количество признаков:", len(feature_columns))

print("Train accuracy:", model.score(X_train, y_train))

print("Validation accuracy:", accuracy_score(
    y_validation, y_pred
))

print(classification_report(
    y_validation,
    y_pred,
    zero_division=0
))

print("Порядок классов:", model.classes_)

print(confusion_matrix(
    y_validation,
    y_pred,
    labels=model.classes_
))

importance = pd.Series(
    model.feature_importances_,
    index=feature_columns
)

print("\nВажные признаки:")

print(importance.sort_values(ascending=False).head(15))

MODEL_DIR = PROJECT_DIR / "models" / language.lower()
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "random_forest.pkl"

joblib.dump(model, MODEL_PATH)

print("\nМодель сохранена:", MODEL_PATH)