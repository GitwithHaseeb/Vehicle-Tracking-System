from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class VehicleBase(BaseModel):
    plate: str = Field(min_length=3, max_length=20)
    vehicle_name: str = Field(min_length=2, max_length=100)
    color: str = Field(min_length=2, max_length=50)
    driver_name: str = Field(min_length=2, max_length=100)
    type: str = Field(min_length=2, max_length=50)
    speed_limit_kmh: float = Field(ge=40, le=220, default=150)
    geofence_center_lat: float | None = None
    geofence_center_lon: float | None = None
    geofence_radius_km: float | None = Field(default=None, ge=0.2, le=2000)
    status: Literal["active", "inactive"] = "active"


class VehicleCreate(VehicleBase):
    pass


class VehicleUpdate(BaseModel):
    plate: str | None = None
    vehicle_name: str | None = None
    color: str | None = None
    driver_name: str | None = None
    type: str | None = None
    speed_limit_kmh: float | None = Field(default=None, ge=40, le=220)
    geofence_center_lat: float | None = None
    geofence_center_lon: float | None = None
    geofence_radius_km: float | None = Field(default=None, ge=0.2, le=2000)
    status: Literal["active", "inactive"] | None = None


class VehicleOut(VehicleBase):
    id: int
    owner_id: int
    created_at: datetime
    current_lat: float | None = None
    current_lon: float | None = None
    current_speed: float | None = None
    last_update: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class TripBase(BaseModel):
    vehicle_id: int
    start_lat: float
    start_lon: float
    end_lat: float
    end_lon: float
    start_time: datetime
    end_time: datetime
    distance_km: float = Field(ge=0)
    fuel_used_liters: float = Field(ge=0)


class TripCreate(TripBase):
    pass


class TripOut(TripBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class LocationOut(BaseModel):
    id: int
    vehicle_id: int
    lat: float
    lon: float
    speed: float
    heading: float
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class AlertOut(BaseModel):
    id: int
    vehicle_id: int
    type: str
    message: str
    timestamp: datetime
    resolved: bool

    model_config = ConfigDict(from_attributes=True)


class EtaRequest(BaseModel):
    vehicle_id: int
    target_lat: float
    target_lon: float


class EtaResponse(BaseModel):
    eta_minutes: float


class AnomalyRequest(BaseModel):
    speed: float
    acceleration: float
    heading_delta: float


class AnomalyResponse(BaseModel):
    is_anomaly: bool
    score: float


class DriverScoreRequest(BaseModel):
    speed_mean: float
    accel_std: float
    brake_events: float


class DriverScoreResponse(BaseModel):
    label: Literal["Eco", "Normal", "Aggressive"]


class ResolveAlertResponse(BaseModel):
    success: bool


class SignupRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    username: str = Field(min_length=3, max_length=60)
    email: str = Field(min_length=6, max_length=120)
    password: str = Field(min_length=6, max_length=120)
    car_number: str = Field(min_length=3, max_length=20)
    vehicle_name: str = Field(min_length=2, max_length=100)
    color: str = Field(min_length=2, max_length=50)
    city: str = Field(min_length=2, max_length=100)
    country: str = Field(min_length=2, max_length=100)
    house_no: str = Field(min_length=1, max_length=60)
    block: str = Field(min_length=1, max_length=60)
    area: str = Field(min_length=2, max_length=120)


class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    full_name: str
    username: str
    email: str
    city: str
    country: str
    house_no: str
    block: str
    area: str
    notify_email: bool
    notify_sms: bool
    notify_push: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserOut
    vehicles: list[VehicleOut]


class NotificationSettingsUpdate(BaseModel):
    notify_email: bool
    notify_sms: bool
    notify_push: bool


class NotificationSettingsOut(BaseModel):
    notify_email: bool
    notify_sms: bool
    notify_push: bool
