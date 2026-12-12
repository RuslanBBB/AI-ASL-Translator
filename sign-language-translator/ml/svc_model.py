import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from backend.config import DATA_PATH
from backend.inference import train_svc
from backend.preprocessing import build_features

df = pd.read_csv(DATA_PATH)
validation_df = df[df["session_id"] == "session_02"]
X_validation = build_features(validation_df)
y_validation = validation_df["label"]
model = train_svc(df)
y_pred = model.predict(X_validation)

print("Accuracy:", accuracy_score(y_validation, y_pred))
print(classification_report(y_validation, y_pred, zero_division=0))

print("Порядок классов:", model.classes_)
print(confusion_matrix(
    y_validation,
    y_pred,
    labels=model.classes_,
))
