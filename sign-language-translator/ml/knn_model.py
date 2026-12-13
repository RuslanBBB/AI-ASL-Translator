from pathlib import Path
from sklearn.neighbors import KNeighborsClassifier
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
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

# fixed_df = pd.read_csv(DATA_PATH) кол-во букв в датасете

# print(fixed_df.shape)
# print(fixed_df["label"].value_counts())


df = pd.read_csv(DATA_PATH)

# обучение

# print(df.head()) первые 5 строк
# print(df.shape) тут табличка наша разделенная удобно

# print(df.columns)

# print(df.dtypes) типы данных

# print(df.info) проверка на пустые значения в столбцах






train_df = df[df["session_id"] == "session_01"]

feature_columns = []

for i in range(21):
    feature_columns.append(f"x{i}")
    feature_columns.append(f"y{i}")
    feature_columns.append(f"z{i}")

X_train = train_df[feature_columns]
y_train = train_df["label"]

model = KNeighborsClassifier(
    n_neighbors=3,
    weights="uniform",
    metric="euclidean"
)

model.fit(X_train, y_train)

KNeighborsClassifier(
    n_neighbors=5,
    weights="uniform",
)

validation_df = df[df["session_id"] == "session_02"]

feature_columns_1 = []

for i in range(21):
    feature_columns_1.append(f"x{i}")
    feature_columns_1.append(f"y{i}")
    feature_columns_1.append(f"z{i}")


X_validation = validation_df[feature_columns_1]
y_validation = validation_df['label']

y_pred = model.predict(X_validation)

# print("Предсказания:", y_pred)
# print("Правильные ответы:", y_validation.to_numpy())

print("Accuracy:", accuracy_score(y_validation, y_pred))

print(classification_report(y_validation, y_pred))

print("Порядок классов:", model.classes_)
print(confusion_matrix(
    y_validation,
    y_pred,
    labels=model.classes_,
))

MODEL_DIR = PROJECT_DIR / "models" / language.lower()
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "knn.pkl"

joblib.dump(model, MODEL_PATH)

print("Модель сохранена:", MODEL_PATH)