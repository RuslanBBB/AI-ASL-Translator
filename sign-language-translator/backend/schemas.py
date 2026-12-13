from pydantic import BaseModel, Field, FiniteFloat

from backend.alphabets import Language


class Landmark(BaseModel):
    x: FiniteFloat
    y: FiniteFloat
    z: FiniteFloat


class PredictRequest(BaseModel):
    language: Language = "ASL"
    landmarks: list[Landmark] = Field(
        min_length=21,
        max_length=21,
        description="One hand's raw MediaPipe landmarks in index order (0–20).",
    )


class PredictResponse(BaseModel):
    label: str
