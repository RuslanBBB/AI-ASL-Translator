import pandas as pd
from fastapi import FastAPI, HTTPException

from backend.inference import get_model
from backend.preprocessing import COORDINATE_COLUMNS, build_features, normalize_landmarks
from backend.schemas import PredictRequest, PredictResponse

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    points = normalize_landmarks(request.landmarks)
    if points is None:
        raise HTTPException(422, "Не удалось определить размер кисти")
    try:
        model = get_model()
    except (FileNotFoundError, ValueError):
        raise HTTPException(503, "Проверь CSV и наличие двух букв в session_01")

    frame = pd.DataFrame([points], columns=COORDINATE_COLUMNS)
    label = model.predict(build_features(frame))[0]
    return PredictResponse(label=label)
