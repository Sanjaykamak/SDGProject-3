from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

from ml.catalog import CROP_NAMES


CropName = Literal[
    "Rice",
    "Wheat",
    "Maize",
    "Cotton",
    "Tomato",
    "Chilli",
    "Groundnut",
    "Sugarcane",
]


class DiseasePredictIn(BaseModel):
    crop: CropName
    crop_age_days: int = Field(ge=1, le=400)
    temperature: float = Field(ge=5, le=50)
    humidity: float = Field(ge=5, le=100)
    rainfall: float = Field(ge=0, le=120)
    soil_moisture: float = Field(ge=1, le=100)
    soil_ph: float = Field(ge=3.5, le=9.5)
    soil_nitrogen: float = Field(ge=0, le=200)
    soil_phosphorus: float = Field(ge=0, le=150)
    soil_potassium: float = Field(ge=0, le=200)
    pest_pressure: float = Field(ge=0, le=100)
    farm_id: Optional[int] = None


class IrrigationPredictIn(BaseModel):
    crop: CropName
    crop_age_days: int = Field(ge=1, le=400)
    farm_area: float = Field(gt=0, le=500)
    temperature: float = Field(ge=5, le=50)
    humidity: float = Field(ge=5, le=100)
    rainfall: float = Field(ge=0, le=120)
    soil_moisture: float = Field(ge=1, le=100)
    soil_type: str = "Loam"
    irrigation_amount: float = Field(ge=0, le=80, description="Recent irrigation in mm")
    expected_rainfall: float = Field(ge=0, le=80)
    wind_speed: float = Field(ge=0, le=20, default=2.5)
    farm_id: Optional[int] = None


class YieldPredictIn(BaseModel):
    crop: CropName
    farm_area: float = Field(gt=0, le=500)
    crop_age_days: int = Field(ge=1, le=400)
    temperature: float = Field(ge=5, le=50)
    rainfall: float = Field(ge=0, le=120)
    soil_moisture: float = Field(ge=1, le=100)
    soil_ph: float = Field(ge=3.5, le=9.5)
    soil_nitrogen: float = Field(ge=0, le=200)
    soil_phosphorus: float = Field(ge=0, le=150)
    soil_potassium: float = Field(ge=0, le=200)
    irrigation: float = Field(ge=0, le=80)
    disease_risk: Optional[str] = "MODERATE"
    disease_probability: Optional[float] = None
    previous_yield: Optional[float] = None
    farm_id: Optional[int] = None


class ScenarioIn(BaseModel):
    scenario: Literal["normal", "heat", "disease", "scarcity", "poor"]


class AlertCreateIn(BaseModel):
    farm_id: Optional[int] = None
    alert_type: str
    severity: str = "INFO"
    title: str
    message: str
    factors: str = ""
    recommended_action: str = ""


class FactorOut(BaseModel):
    factor: str
    value: float
    impact: str
    score: float
    note: str


class DiseasePredictOut(BaseModel):
    probability: float
    risk_level: str
    factors: list[FactorOut]
    explanation: str
    recommended_action: str
    stored_id: Optional[int] = None
    disclaimer: str


class IrrigationPredictOut(BaseModel):
    irrigation_mm: float
    irrigation_level: str
    water_litres: float
    farm_area: float
    current_irrigation_mm: float
    potential_saving_mm: float
    potential_saving_litres: float
    factors: list[FactorOut]
    explanation: str
    water_saving_note: str
    stored_id: Optional[int] = None
    disclaimer: str


class YieldPredictOut(BaseModel):
    yield_t_ha: float
    yield_low: float
    yield_high: float
    total_production_t: float
    yield_category: str
    farm_area: float
    factors: list[FactorOut]
    explanation: str
    recommended_action: str
    range_method: str
    stored_id: Optional[int] = None
    disclaimer: str
