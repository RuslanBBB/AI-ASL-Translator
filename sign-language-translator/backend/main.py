import logging

from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.alphabets import ALPHABET, Language
from backend.auth import initialize_database, router as auth_router
from backend.inference import load_model, predict_label
from backend.schemas import PredictRequest, PredictResponse


PROJECT_DIR = Path(__file__).resolve().parent.parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv(PROJECT_DIR / ".env")
    app.state.models = {}
    app.state.model_errors = {}
    for language in ALPHABET:
        try:
            app.state.models[language] = load_model(language)
        except RuntimeError as error:
            app.state.model_errors[language] = str(error)
            logging.warning("%s", error)
    initialize_database()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)


@app.middleware("http")
async def fresh_client_code(request: Request, call_next):
    response = await call_next(request)
    if (request.url.path in ("/", "/predict")
            or request.url.path.endswith((".html", ".js"))
            or request.url.path.startswith("/api/")):
        response.headers["Cache-Control"] = "no-store"
    return response



@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, request: Request) -> PredictResponse:
    if payload.language not in request.app.state.models:
        raise HTTPException(503, detail=request.app.state.model_errors[payload.language])
    try:
        label = predict_label(request.app.state.models[payload.language], payload.landmarks)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return PredictResponse(label=label)


@app.get("/api/recognition")
def recognition(language: Language, request: Request):
    model = request.app.state.models.get(language)
    return {
        "language": language,
        "available": model is not None,
        "labels": [str(label) for label in model.classes_] if model is not None else [],
        "detail": request.app.state.model_errors.get(language),
    }


@app.get("/hand-landmarker.task", include_in_schema=False)
def hand_landmarker():
    return FileResponse(PROJECT_DIR / "models" / "hand_landmarker.task")


app.mount("/", StaticFiles(directory=PROJECT_DIR / "frontend", html=True), name="frontend")
