from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.alphabets import ALPHABET
from backend.auth import initialize_database, router as auth_router
from backend.inference import load_model, predict_label
from backend.motion import predict_motion
from backend.schemas import MotionRequest, MotionResponse, PredictRequest, PredictResponse


PROJECT_DIR = Path(__file__).resolve().parent.parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv(PROJECT_DIR / ".env")
    app.state.models = {language: load_model(language) for language in ALPHABET}
    initialize_database()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, request: Request) -> PredictResponse:
    try:
        label = predict_label(request.app.state.models[payload.language], payload.landmarks)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return PredictResponse(label=label)


@app.post("/predict/motion")
def motion(payload: MotionRequest) -> MotionResponse:
    return MotionResponse(label=predict_motion(payload.language, payload.frames))


@app.get("/hand-landmarker.task", include_in_schema=False)
def hand_landmarker():
    return FileResponse(PROJECT_DIR / "models" / "hand_landmarker.task")


app.mount("/", StaticFiles(directory=PROJECT_DIR / "frontend", html=True), name="frontend")
