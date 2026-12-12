from pydantic import BaseModel, Field, FiniteFloat

class Landmark(BaseModel):
    x: FiniteFloat
    y: FiniteFloat
    z: FiniteFloat


class PredictRequest(BaseModel):
    landmarks: list[Landmark] = Field(min_length=21, max_length=21)


class PredictResponse(BaseModel):
    label: str
