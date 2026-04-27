import math

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.auth import get_current_user
from app.database import get_db
from app.ml_models.train import ModelRegistry

router = APIRouter(tags=["prediction"])
registry: ModelRegistry | None = None


def set_registry(models_registry: ModelRegistry) -> None:
    global registry
    registry = models_registry


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius * c


@router.post("/predict/eta", response_model=schemas.EtaResponse)
def predict_eta(payload: schemas.EtaRequest, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if not registry:
        raise HTTPException(status_code=503, detail="Model registry not ready")
    vehicle = crud.get_vehicle_for_owner(db, payload.vehicle_id, current_user.id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    latest = crud.get_latest_location_for_vehicle(db, payload.vehicle_id)
    if not latest:
        raise HTTPException(status_code=404, detail="Vehicle location not found")
    dist = _distance_km(latest.lat, latest.lon, payload.target_lat, payload.target_lon)
    eta = registry.predict_eta(distance_km=dist, speed_kmh=max(5.0, latest.speed))
    return schemas.EtaResponse(eta_minutes=eta)


@router.post("/detect/anomaly", response_model=schemas.AnomalyResponse)
def detect_anomaly(payload: schemas.AnomalyRequest, current_user=Depends(get_current_user)):
    if not registry:
        raise HTTPException(status_code=503, detail="Model registry not ready")
    is_anomaly, score = registry.anomaly.detect(payload.speed, payload.acceleration, payload.heading_delta)
    return schemas.AnomalyResponse(is_anomaly=is_anomaly, score=score)


@router.post("/score/driver", response_model=schemas.DriverScoreResponse)
def score_driver(payload: schemas.DriverScoreRequest, current_user=Depends(get_current_user)):
    if not registry:
        raise HTTPException(status_code=503, detail="Model registry not ready")
    label = registry.behavior.score(payload.speed_mean, payload.accel_std, payload.brake_events)
    return schemas.DriverScoreResponse(label=label)


@router.post("/train")
def train_models(current_user=Depends(get_current_user)):
    if not registry:
        raise HTTPException(status_code=503, detail="Model registry not ready")
    registry.train_all()
    return {"success": True}
