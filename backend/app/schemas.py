from datetime import date
from typing import Optional, List
from pydantic import BaseModel, Field


class SaleIn(BaseModel):
    date: date
    item: str
    quantity: float
    price: Optional[float] = None


class EventIn(BaseModel):
    date: date
    name: str
    impact: float = Field(default=0.0, description="Fractional impact, e.g. 0.2 for +20%")


class PredictionOut(BaseModel):
    date: date
    item: str
    predicted_quantity: float
    recommended_stock: float


class OverrideIn(BaseModel):
    date: date
    item: str
    predicted_quantity: float


class WeeklyPredictionsOut(BaseModel):
    predictions: List[PredictionOut]



