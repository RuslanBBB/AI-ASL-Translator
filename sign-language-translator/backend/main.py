from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request

from backend.inference import load_model, predict_label
from backend.schemas import PredictRequest, PredictResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = load_model()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, request: Request) -> PredictResponse:
    try:
        label = predict_label(request.app.state.model, payload.landmarks)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return PredictResponse(label=label)
