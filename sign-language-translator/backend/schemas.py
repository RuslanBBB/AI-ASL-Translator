from typing import Annotated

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


class MotionRequest(BaseModel):
    language: Language
    frames: list[Annotated[list[Landmark], Field(min_length=21, max_length=21)]] = Field(
        min_length=8, max_length=40
    )


class MotionResponse(BaseModel):
    label: str | None
