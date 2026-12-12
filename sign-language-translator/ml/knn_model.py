import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from backend.config import DATA_PATH
from backend.preprocessing import COORDINATE_COLUMNS

df = pd.read_csv(DATA_PATH)
train_df = df[df["session_id"] == "session_01"]
validation_df = df[df["session_id"] == "session_02"]

model = KNeighborsClassifier(n_neighbors=5)
model.fit(train_df[COORDINATE_COLUMNS], train_df["label"])
y_validation = validation_df["label"]
y_pred = model.predict(validation_df[COORDINATE_COLUMNS])

print("Accuracy:", accuracy_score(y_validation, y_pred))

print(classification_report(y_validation, y_pred))

print("Порядок классов:", model.classes_)
print(confusion_matrix(
    y_validation,
    y_pred,
    labels=model.classes_,
))