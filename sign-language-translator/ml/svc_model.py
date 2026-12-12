from pathlib import Path
import sys

import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

PROJECT_DIR = Path(__file__).resolve().parent.parent
if not __package__:
    # VS Code's Run Python File starts this script directly.
    sys.path.insert(0, str(PROJECT_DIR))

from backend.preprocessing import build_features

DATA_PATH = PROJECT_DIR / "data" / "landmarks_xyz.csv"


df = pd.read_csv(DATA_PATH)

train_df = df[df["session_id"] == "session_01"]
validation_df = df[df["session_id"] == "session_02"]

X_train = build_features(train_df)
y_train = train_df["label"]

X_validation = build_features(validation_df)
y_validation = validation_df["label"]
model = make_pipeline(
    StandardScaler(),
    SVC(C=100, kernel="rbf",gamma='scale')
)

model.fit(X_train,y_train)
y_pred = model.predict(X_validation)

print("Accuracy:", accuracy_score(y_validation, y_pred))
print(classification_report(y_validation, y_pred, zero_division=0))

print("Порядок классов:", model.classes_)
print(confusion_matrix(
    y_validation,
    y_pred,
    labels=model.classes_,
))
