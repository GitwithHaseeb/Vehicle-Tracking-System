from datetime import datetime

from sqlalchemy import and_, desc, func, select
from sqlalchemy.orm import Session

from app import models, schemas


def create_vehicle(db: Session, payload: schemas.VehicleCreate, owner_id: int) -> models.Vehicle:
    vehicle = models.Vehicle(**payload.model_dump(), owner_id=owner_id)
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


def list_vehicles(db: Session, owner_id: int | None = None) -> list[models.Vehicle]:
    stmt = select(models.Vehicle).order_by(models.Vehicle.id)
    if owner_id is not None:
        stmt = stmt.where(models.Vehicle.owner_id == owner_id)
    return list(db.scalars(stmt).all())


def get_vehicle(db: Session, vehicle_id: int) -> models.Vehicle | None:
    return db.get(models.Vehicle, vehicle_id)


def get_vehicle_for_owner(db: Session, vehicle_id: int, owner_id: int) -> models.Vehicle | None:
    stmt = select(models.Vehicle).where(models.Vehicle.id == vehicle_id, models.Vehicle.owner_id == owner_id)
    return db.scalars(stmt).first()


def update_vehicle(db: Session, vehicle: models.Vehicle, payload: schemas.VehicleUpdate) -> models.Vehicle:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(vehicle, field, value)
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


def delete_vehicle(db: Session, vehicle: models.Vehicle) -> None:
    db.delete(vehicle)
    db.commit()


def create_trip(db: Session, payload: schemas.TripCreate) -> models.Trip:
    trip = models.Trip(**payload.model_dump())
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


def list_trips(
    db: Session,
    vehicle_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    owner_id: int | None = None,
) -> list[models.Trip]:
    conditions = []
    if vehicle_id:
        conditions.append(models.Trip.vehicle_id == vehicle_id)
    if start_date:
        conditions.append(models.Trip.start_time >= start_date)
    if end_date:
        conditions.append(models.Trip.end_time <= end_date)
    if owner_id is not None:
        stmt = (
            select(models.Trip)
            .join(models.Vehicle, models.Trip.vehicle_id == models.Vehicle.id)
            .where(models.Vehicle.owner_id == owner_id)
            .order_by(desc(models.Trip.start_time))
        )
    else:
        stmt = select(models.Trip).order_by(desc(models.Trip.start_time))
    if conditions:
        stmt = stmt.where(and_(*conditions))
    return list(db.scalars(stmt).all())


def create_location(
    db: Session,
    vehicle_id: int,
    lat: float,
    lon: float,
    speed: float,
    heading: float,
    timestamp: datetime,
) -> models.Location:
    loc = models.Location(
        vehicle_id=vehicle_id,
        lat=lat,
        lon=lon,
        speed=speed,
        heading=heading,
        timestamp=timestamp,
    )
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc


def get_latest_location_for_vehicle(db: Session, vehicle_id: int) -> models.Location | None:
    stmt = (
        select(models.Location)
        .where(models.Location.vehicle_id == vehicle_id)
        .order_by(desc(models.Location.timestamp))
        .limit(1)
    )
    return db.scalars(stmt).first()


def create_alert(db: Session, vehicle_id: int, alert_type: str, message: str) -> models.Alert:
    alert = models.Alert(vehicle_id=vehicle_id, type=alert_type, message=message, resolved=False)
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def list_alerts(db: Session, unresolved_only: bool = False, owner_id: int | None = None) -> list[models.Alert]:
    stmt = select(models.Alert).order_by(desc(models.Alert.timestamp))
    if owner_id is not None:
        stmt = stmt.join(models.Vehicle, models.Alert.vehicle_id == models.Vehicle.id).where(
            models.Vehicle.owner_id == owner_id
        )
    if unresolved_only:
        stmt = stmt.where(models.Alert.resolved.is_(False))
    return list(db.scalars(stmt).all())


def resolve_alert(db: Session, alert_id: int) -> models.Alert | None:
    alert = db.get(models.Alert, alert_id)
    if not alert:
        return None
    alert.resolved = True
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def analytics_overview(db: Session) -> dict:
    vehicles_online = db.scalar(
        select(func.count(models.Vehicle.id)).where(models.Vehicle.status == "active")
    ) or 0

    avg_speed = db.scalar(select(func.avg(models.Location.speed))) or 0.0

    active_alerts = db.scalar(
        select(func.count(models.Alert.id)).where(models.Alert.resolved.is_(False))
    ) or 0

    return {
        "vehicles_online": int(vehicles_online),
        "average_speed": float(avg_speed),
        "active_alerts": int(active_alerts),
    }


def analytics_overview_for_owner(db: Session, owner_id: int) -> dict:
    vehicles_online = db.scalar(
        select(func.count(models.Vehicle.id)).where(models.Vehicle.status == "active", models.Vehicle.owner_id == owner_id)
    ) or 0
    avg_speed = db.scalar(
        select(func.avg(models.Location.speed))
        .join(models.Vehicle, models.Location.vehicle_id == models.Vehicle.id)
        .where(models.Vehicle.owner_id == owner_id)
    ) or 0.0
    active_alerts = db.scalar(
        select(func.count(models.Alert.id))
        .join(models.Vehicle, models.Alert.vehicle_id == models.Vehicle.id)
        .where(models.Alert.resolved.is_(False), models.Vehicle.owner_id == owner_id)
    ) or 0
    return {"vehicles_online": int(vehicles_online), "average_speed": float(avg_speed), "active_alerts": int(active_alerts)}


def get_user_by_email(db: Session, email: str) -> models.User | None:
    stmt = select(models.User).where(models.User.email == email)
    return db.scalars(stmt).first()


def get_user_by_username(db: Session, username: str) -> models.User | None:
    stmt = select(models.User).where(models.User.username == username)
    return db.scalars(stmt).first()


def create_user(
    db: Session,
    full_name: str,
    username: str,
    email: str,
    city: str,
    country: str,
    house_no: str,
    block: str,
    area: str,
    password_hash: str,
) -> models.User:
    user = models.User(
        full_name=full_name,
        username=username,
        email=email,
        city=city,
        country=country,
        house_no=house_no,
        block=block,
        area=area,
        password_hash=password_hash,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
