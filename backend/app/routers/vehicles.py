from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/vehicles", tags=["vehicles"])


@router.get("", response_model=list[schemas.VehicleOut])
def get_vehicles(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    vehicles = crud.list_vehicles(db, owner_id=current_user.id)
    out: list[schemas.VehicleOut] = []
    for vehicle in vehicles:
        latest = crud.get_latest_location_for_vehicle(db, vehicle.id)
        out.append(
            schemas.VehicleOut(
                id=vehicle.id,
                plate=vehicle.plate,
                vehicle_name=vehicle.vehicle_name,
                color=vehicle.color,
                driver_name=vehicle.driver_name,
                type=vehicle.type,
                speed_limit_kmh=vehicle.speed_limit_kmh,
                geofence_center_lat=vehicle.geofence_center_lat,
                geofence_center_lon=vehicle.geofence_center_lon,
                geofence_radius_km=vehicle.geofence_radius_km,
                status=vehicle.status,
                owner_id=vehicle.owner_id,
                created_at=vehicle.created_at,
                current_lat=latest.lat if latest else None,
                current_lon=latest.lon if latest else None,
                current_speed=latest.speed if latest else None,
                last_update=latest.timestamp if latest else None,
            )
        )
    return out


@router.post("", response_model=schemas.VehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(payload: schemas.VehicleCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return crud.create_vehicle(db, payload, owner_id=current_user.id)


@router.put("/{vehicle_id}", response_model=schemas.VehicleOut)
def update_vehicle(vehicle_id: int, payload: schemas.VehicleUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    vehicle = crud.get_vehicle_for_owner(db, vehicle_id, current_user.id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return crud.update_vehicle(db, vehicle, payload)


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(vehicle_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    vehicle = crud.get_vehicle_for_owner(db, vehicle_id, current_user.id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    crud.delete_vehicle(db, vehicle)
