from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Crop(Base):
    __tablename__ = "crops"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    typical_yield_min: Mapped[float] = mapped_column(Float)
    typical_yield_max: Mapped[float] = mapped_column(Float)
    water_need_mm: Mapped[float] = mapped_column(Float)
    disease_humidity_sensitivity: Mapped[float] = mapped_column(Float)
    growing_days: Mapped[int] = mapped_column(Integer)
    opt_temp: Mapped[float] = mapped_column(Float)
    opt_moisture: Mapped[float] = mapped_column(Float)
    opt_ph: Mapped[float] = mapped_column(Float)

    farms: Mapped[list["Farm"]] = relationship(back_populates="crop")


class Farm(Base):
    __tablename__ = "farms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    location: Mapped[str] = mapped_column(String(128), nullable=False)
    district: Mapped[str] = mapped_column(String(128), nullable=False)
    state: Mapped[str] = mapped_column(String(64), default="Telangana")
    country: Mapped[str] = mapped_column(String(64), default="India")
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    crop_id: Mapped[int] = mapped_column(ForeignKey("crops.id"))
    farm_area_hectares: Mapped[float] = mapped_column(Float)
    soil_type: Mapped[str] = mapped_column(String(64))
    bias_profile: Mapped[str] = mapped_column(String(32), default="balanced")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    crop: Mapped[Crop] = relationship(back_populates="farms")


class SoilReading(Base):
    __tablename__ = "soil_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    soil_moisture: Mapped[float] = mapped_column(Float)
    soil_ph: Mapped[float] = mapped_column(Float)
    soil_nitrogen: Mapped[float] = mapped_column(Float)
    soil_phosphorus: Mapped[float] = mapped_column(Float)
    soil_potassium: Mapped[float] = mapped_column(Float)
    soil_type: Mapped[str] = mapped_column(String(64))
    source: Mapped[str] = mapped_column(String(16), default="DEMO")


class WeatherReading(Base):
    __tablename__ = "weather_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    temperature: Mapped[float] = mapped_column(Float)
    humidity: Mapped[float] = mapped_column(Float)
    rainfall: Mapped[float] = mapped_column(Float)
    wind_speed: Mapped[float] = mapped_column(Float)
    expected_rainfall: Mapped[float] = mapped_column(Float, default=0.0)
    source: Mapped[str] = mapped_column(String(16), default="DEMO")


class CropHealth(Base):
    __tablename__ = "crop_health"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    crop_age_days: Mapped[int] = mapped_column(Integer)
    health_score: Mapped[float] = mapped_column(Float)
    health_status: Mapped[str] = mapped_column(String(32))
    pest_pressure: Mapped[float] = mapped_column(Float)
    irrigation_amount: Mapped[float] = mapped_column(Float, default=0.0)
    previous_yield: Mapped[float] = mapped_column(Float, default=0.0)
    source: Mapped[str] = mapped_column(String(16), default="DEMO")
    scenario: Mapped[str] = mapped_column(String(32), default="normal")


class DiseasePrediction(Base):
    __tablename__ = "disease_predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int | None] = mapped_column(ForeignKey("farms.id"), nullable=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    crop: Mapped[str] = mapped_column(String(64))
    probability: Mapped[float] = mapped_column(Float)
    risk_level: Mapped[str] = mapped_column(String(16))
    factors_json: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    recommended_action: Mapped[str] = mapped_column(Text)
    scenario: Mapped[str] = mapped_column(String(32), default="normal")
    source: Mapped[str] = mapped_column(String(16), default="DEMO")


class IrrigationPrediction(Base):
    __tablename__ = "irrigation_predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int | None] = mapped_column(ForeignKey("farms.id"), nullable=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    crop: Mapped[str] = mapped_column(String(64))
    irrigation_mm: Mapped[float] = mapped_column(Float)
    irrigation_level: Mapped[str] = mapped_column(String(16))
    water_litres: Mapped[float] = mapped_column(Float)
    current_irrigation_mm: Mapped[float] = mapped_column(Float, default=0.0)
    potential_saving_mm: Mapped[float] = mapped_column(Float, default=0.0)
    potential_saving_litres: Mapped[float] = mapped_column(Float, default=0.0)
    factors_json: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    water_saving_note: Mapped[str] = mapped_column(Text)
    scenario: Mapped[str] = mapped_column(String(32), default="normal")
    source: Mapped[str] = mapped_column(String(16), default="DEMO")


class YieldPrediction(Base):
    __tablename__ = "yield_predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int | None] = mapped_column(ForeignKey("farms.id"), nullable=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    crop: Mapped[str] = mapped_column(String(64))
    yield_t_ha: Mapped[float] = mapped_column(Float)
    yield_low: Mapped[float] = mapped_column(Float)
    yield_high: Mapped[float] = mapped_column(Float)
    total_production_t: Mapped[float] = mapped_column(Float)
    yield_category: Mapped[str] = mapped_column(String(16))
    factors_json: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    recommended_action: Mapped[str] = mapped_column(Text)
    scenario: Mapped[str] = mapped_column(String(32), default="normal")
    source: Mapped[str] = mapped_column(String(16), default="DEMO")


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int | None] = mapped_column(ForeignKey("farms.id"), nullable=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    alert_type: Mapped[str] = mapped_column(String(48), index=True)
    severity: Mapped[str] = mapped_column(String(16))
    title: Mapped[str] = mapped_column(String(160))
    message: Mapped[str] = mapped_column(Text)
    factors: Mapped[str] = mapped_column(Text, default="")
    recommended_action: Mapped[str] = mapped_column(Text)
    acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    scenario: Mapped[str] = mapped_column(String(32), default="normal")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int | None] = mapped_column(ForeignKey("farms.id"), nullable=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    category: Mapped[str] = mapped_column(String(48))
    title: Mapped[str] = mapped_column(String(160))
    message: Mapped[str] = mapped_column(Text)
    priority: Mapped[int] = mapped_column(Integer, default=2)
    scenario: Mapped[str] = mapped_column(String(32), default="normal")


class HistoricalEvent(Base):
    __tablename__ = "historical_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    event_type: Mapped[str] = mapped_column(String(48))
    description: Mapped[str] = mapped_column(Text)
    values_json: Mapped[str] = mapped_column(Text, default="{}")
    scenario: Mapped[str] = mapped_column(String(32), default="normal")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(128))
    role: Mapped[str] = mapped_column(String(32), default="operator")


class DataUpload(Base):
    __tablename__ = "data_uploads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    records: Mapped[int] = mapped_column(Integer, default=0)
    columns: Mapped[int] = mapped_column(Integer, default=0)
    source_type: Mapped[str] = mapped_column(String(16), default="USER")
    status: Mapped[str] = mapped_column(String(32), default="accepted")
    notes: Mapped[str] = mapped_column(Text, default="")
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class UploadedRecord(Base):
    __tablename__ = "uploaded_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    upload_id: Mapped[int] = mapped_column(ForeignKey("data_uploads.id"), index=True)
    payload_json: Mapped[str] = mapped_column(Text)
    source_type: Mapped[str] = mapped_column(String(16), default="USER")


class AppState(Base):
    __tablename__ = "app_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    scenario: Mapped[str] = mapped_column(String(32), default="normal")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
