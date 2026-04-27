from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.auth import create_access_token, get_current_user, hash_password, verify_password
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=schemas.AuthResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: schemas.SignupRequest, db: Session = Depends(get_db)):
    if crud.get_user_by_email(db, payload.email):
        raise HTTPException(status_code=409, detail="Email already exists")
    if crud.get_user_by_username(db, payload.username):
        raise HTTPException(status_code=409, detail="Username already exists")

    user = crud.create_user(
        db=db,
        full_name=payload.full_name,
        username=payload.username,
        email=payload.email.lower(),
        city=payload.city,
        country=payload.country,
        house_no=payload.house_no,
        block=payload.block,
        area=payload.area,
        password_hash=hash_password(payload.password),
    )
    vehicle = crud.create_vehicle(
        db=db,
        owner_id=user.id,
        payload=schemas.VehicleCreate(
            plate=payload.car_number.upper(),
            vehicle_name=payload.vehicle_name,
            color=payload.color,
            driver_name=payload.full_name,
            type=payload.vehicle_name,
            status="active",
        ),
    )
    token = create_access_token(user.id)
    return schemas.AuthResponse(
        access_token=token,
        user=user,
        vehicles=[schemas.VehicleOut.model_validate(vehicle)],
    )


@router.post("/login", response_model=schemas.AuthResponse)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, payload.email.lower())
    if not user:
        user = crud.get_user_by_username(db, payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    vehicles = crud.list_vehicles(db, owner_id=user.id)
    token = create_access_token(user.id)
    return schemas.AuthResponse(
        access_token=token,
        user=user,
        vehicles=[schemas.VehicleOut.model_validate(item) for item in vehicles],
    )


@router.get("/me", response_model=schemas.AuthResponse)
def me(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    vehicles = crud.list_vehicles(db, owner_id=current_user.id)
    token = create_access_token(current_user.id)
    return schemas.AuthResponse(
        access_token=token,
        user=current_user,
        vehicles=[schemas.VehicleOut.model_validate(item) for item in vehicles],
    )
