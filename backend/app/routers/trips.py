from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/trips", tags=["trips"])


@router.get("", response_model=list[schemas.TripOut])
def get_trips(
    vehicle_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.list_trips(
        db,
        vehicle_id=vehicle_id,
        start_date=start_date,
        end_date=end_date,
        owner_id=current_user.id,
    )


@router.post("", response_model=schemas.TripOut)
def create_trip(payload: schemas.TripCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    vehicle = crud.get_vehicle_for_owner(db, payload.vehicle_id, current_user.id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return crud.create_trip(db, payload)
