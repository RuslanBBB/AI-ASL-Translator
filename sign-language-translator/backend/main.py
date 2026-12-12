from fastapi import FastAPI
from pydantic import BaseModel, Field, FiniteFloat
from backend.schemas import PredictRequest, PredictResponse



class Landmark(BaseModel):
    x: FiniteFloat
    y: FiniteFloat
    z: FiniteFloat


class PredictRequest(BaseModel):
    landmarks: list[Landmark] = Field(min_length=21, max_length=21)


class PredictResponse(BaseModel):
    label: str


app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest) -> PredictResponse:
    return PredictResponse(label="A")