from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class FarmOut(ORMModel):
    id: int
    name: str
    location: str
    district: str
    state: str
    country: str
    latitude: float
    longitude: float
    crop_id: int
    crop_name: Optional[str] = None
    farm_area_hectares: float
    soil_type: str
    bias_profile: str


class CropOut(ORMModel):
    id: int
    name: str
    typical_yield_min: float
    typical_yield_max: float
    water_need_mm: float
    growing_days: int
    opt_temp: float
    opt_moisture: float
    opt_ph: float


class AlertOut(ORMModel):
    id: int
    farm_id: Optional[int]
    farm_name: Optional[str] = None
    location: Optional[str] = None
    timestamp: datetime
    alert_type: str
    severity: str
    title: str
    message: str
    factors: str
    recommended_action: str
    acknowledged: bool
    scenario: str


class RecommendationOut(ORMModel):
    id: int
    farm_id: Optional[int]
    farm_name: Optional[str] = None
    location: Optional[str] = None
    timestamp: datetime
    category: str
    title: str
    message: str
    priority: int
    scenario: str
