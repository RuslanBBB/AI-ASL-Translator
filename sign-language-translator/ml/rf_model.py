import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from backend.config import DATA_PATH, MODELS_DIR, LANGUAGE
from backend.preprocessing import build_features

df = pd.read_csv(DATA_PATH)
train_df = df[df["session_id"] == "session_01"]
validation_df = df[df["session_id"] == "session_02"]
X_train = build_features(train_df)
X_validation = build_features(validation_df)
feature_columns = X_train.columns
y_train = train_df["label"]
y_validation = validation_df["label"]

# Создание Random Forest

model = RandomForestClassifier(
    n_estimators=200,
    criterion="gini",
    max_features="sqrt",
    random_state=42,
    n_jobs=-1
)


# Обучение модели

model.fit(X_train, y_train)


# Предсказание

y_pred = model.predict(X_validation)


# Оценка качества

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


# Важность признаков

importance = pd.Series(
    model.feature_importances_,
    index=feature_columns
)

print("\nВажные признаки:")

print(importance.sort_values(ascending=False).head(15))


# Сохранение модели

MODELS_DIR.mkdir(parents=True, exist_ok=True)
MODEL_PATH = MODELS_DIR / ("random_forest.pkl" if LANGUAGE == "asl" else "rsl_rf.pkl")
joblib.dump(model, MODEL_PATH)
print("Модель сохранена:", MODEL_PATH)
