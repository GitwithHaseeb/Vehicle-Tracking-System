import asyncio
import math
from dataclasses import dataclass
from datetime import datetime
from random import Random

from sqlalchemy.orm import Session

from app import crud, models
from app.config import get_settings
from app.ml_models.train import ModelRegistry
from app.websocket_manager import WebSocketManager

settings = get_settings()


@dataclass
class SimState:
    lat: float
    lon: float
    speed: float
    heading: float
    last_speed: float


@dataclass
class SimBounds:
    min_lat: float
    max_lat: float
    min_lon: float
    max_lon: float


@dataclass
class TripState:
    home_lat: float
    home_lon: float
    in_trip: bool
    start_lat: float
    start_lon: float
    start_time: datetime | None
    distance_km: float
    last_lat: float
    last_lon: float


class VehicleSimulationService:
    def __init__(self, ws_manager: WebSocketManager, models_registry: ModelRegistry) -> None:
        self.ws_manager = ws_manager
        self.models_registry = models_registry
        self.rng = Random(99)
        self.states: dict[int, SimState] = {}
        self.vehicle_bounds: dict[int, SimBounds] = {}
        self.trip_states: dict[int, TripState] = {}
        self.city_bounds: dict[str, SimBounds] = {
            "lahore": SimBounds(31.40, 31.66, 74.18, 74.45),
            "karachi": SimBounds(24.77, 25.06, 66.95, 67.30),
            "islamabad": SimBounds(33.58, 33.80, 72.95, 73.24),
            "rawalpindi": SimBounds(33.50, 33.68, 72.96, 73.16),
            "faisalabad": SimBounds(31.32, 31.56, 72.95, 73.22),
            "multan": SimBounds(30.10, 30.30, 71.40, 71.62),
            "gujranwala": SimBounds(32.10, 32.24, 74.10, 74.26),
            "peshawar": SimBounds(33.94, 34.09, 71.44, 71.62),
            "sialkot": SimBounds(32.45, 32.55, 74.46, 74.58),
            "attock": SimBounds(33.72, 33.82, 72.28, 72.44),
        }

    def _bounds_for_vehicle(self, vehicle) -> SimBounds:
        city = (vehicle.owner.city if vehicle.owner else "").lower()
        return self.city_bounds.get(
            city,
            SimBounds(
                settings.simulation_bounds_min_lat,
                settings.simulation_bounds_max_lat,
                settings.simulation_bounds_min_lon,
                settings.simulation_bounds_max_lon,
            ),
        )

    def _within_bounds(self, lat: float, lon: float, bounds: SimBounds) -> bool:
        return bounds.min_lat <= lat <= bounds.max_lat and bounds.min_lon <= lon <= bounds.max_lon

    def _haversine_km(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        radius = 6371.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
        )
        return radius * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))

    def initialize_vehicle_states(self, db: Session) -> None:
        vehicles = crud.list_vehicles(db)
        for vehicle in vehicles:
            bounds = self._bounds_for_vehicle(vehicle)
            self.vehicle_bounds[vehicle.id] = bounds
            latest = crud.get_latest_location_for_vehicle(db, vehicle.id)
            if latest:
                lat = latest.lat
                lon = latest.lon
                if not self._within_bounds(lat, lon, bounds):
                    lat = self.rng.uniform(bounds.min_lat, bounds.max_lat)
                    lon = self.rng.uniform(bounds.min_lon, bounds.max_lon)
                self.states[vehicle.id] = SimState(
                    lat=lat,
                    lon=lon,
                    speed=latest.speed,
                    heading=latest.heading,
                    last_speed=latest.speed,
                )
                self.trip_states[vehicle.id] = TripState(
                    home_lat=lat,
                    home_lon=lon,
                    in_trip=False,
                    start_lat=lat,
                    start_lon=lon,
                    start_time=None,
                    distance_km=0.0,
                    last_lat=lat,
                    last_lon=lon,
                )
            else:
                init_lat = self.rng.uniform(bounds.min_lat, bounds.max_lat)
                init_lon = self.rng.uniform(bounds.min_lon, bounds.max_lon)
                self.states[vehicle.id] = SimState(
                    lat=init_lat,
                    lon=init_lon,
                    speed=self.rng.uniform(10, 50),
                    heading=self.rng.uniform(0, 360),
                    last_speed=20.0,
                )
                self.trip_states[vehicle.id] = TripState(
                    home_lat=init_lat,
                    home_lon=init_lon,
                    in_trip=False,
                    start_lat=init_lat,
                    start_lon=init_lon,
                    start_time=None,
                    distance_km=0.0,
                    last_lat=init_lat,
                    last_lon=init_lon,
                )

    async def emit_snapshot(self, db: Session) -> None:
        payload = []
        for vehicle in crud.list_vehicles(db):
            latest = crud.get_latest_location_for_vehicle(db, vehicle.id)
            payload.append(
                {
                    "vehicle_id": vehicle.id,
                    "plate": vehicle.plate,
                    "driver_name": vehicle.driver_name,
                    "type": vehicle.type,
                    "status": vehicle.status,
                    "lat": latest.lat if latest else None,
                    "lon": latest.lon if latest else None,
                    "speed": latest.speed if latest else 0.0,
                    "heading": latest.heading if latest else 0.0,
                    "timestamp": latest.timestamp.isoformat() if latest else datetime.utcnow().isoformat(),
                }
            )
        await self.ws_manager.broadcast({"type": "snapshot", "data": payload})

    async def tick(self, db: Session) -> None:
        now = datetime.utcnow()
        vehicles = crud.list_vehicles(db)
        for vehicle in vehicles:
            if vehicle.id not in self.states:
                bounds = self._bounds_for_vehicle(vehicle)
                self.vehicle_bounds[vehicle.id] = bounds
                self.states[vehicle.id] = SimState(
                    lat=self.rng.uniform(bounds.min_lat, bounds.max_lat),
                    lon=self.rng.uniform(bounds.min_lon, bounds.max_lon),
                    speed=self.rng.uniform(10, 45),
                    heading=self.rng.uniform(0, 360),
                    last_speed=20.0,
                )
                self.trip_states[vehicle.id] = TripState(
                    home_lat=self.states[vehicle.id].lat,
                    home_lon=self.states[vehicle.id].lon,
                    in_trip=False,
                    start_lat=self.states[vehicle.id].lat,
                    start_lon=self.states[vehicle.id].lon,
                    start_time=None,
                    distance_km=0.0,
                    last_lat=self.states[vehicle.id].lat,
                    last_lon=self.states[vehicle.id].lon,
                )
            state = self.states[vehicle.id]
            bounds = self.vehicle_bounds.get(vehicle.id) or self._bounds_for_vehicle(vehicle)
            self.vehicle_bounds[vehicle.id] = bounds
            trip_state = self.trip_states[vehicle.id]

            state.heading = (state.heading + self.rng.uniform(-20, 20)) % 360
            speed_shift = self.rng.uniform(-10, 12)
            if self.rng.random() < 0.08:
                speed_shift += self.rng.uniform(25, 45)
            state.speed = max(0, min(180, state.speed + speed_shift))

            # Convert heading and speed to small lat/lon shifts in each simulation step.
            meters_per_second = state.speed * 1000 / 3600
            delta = meters_per_second * self.rng.uniform(1.8, 3.7)
            angle = math.radians(state.heading)
            state.lat += (delta / 111_320) * math.cos(angle)
            state.lon += (delta / 84_390) * math.sin(angle)

            state.lat = min(max(state.lat, bounds.min_lat), bounds.max_lat)
            state.lon = min(max(state.lon, bounds.min_lon), bounds.max_lon)

            segment_distance = self._haversine_km(trip_state.last_lat, trip_state.last_lon, state.lat, state.lon)
            trip_state.last_lat = state.lat
            trip_state.last_lon = state.lon
            distance_from_home = self._haversine_km(state.lat, state.lon, trip_state.home_lat, trip_state.home_lon)

            if not trip_state.in_trip and distance_from_home > 1.2 and state.speed > 10:
                trip_state.in_trip = True
                trip_state.start_lat = trip_state.home_lat
                trip_state.start_lon = trip_state.home_lon
                trip_state.start_time = now
                trip_state.distance_km = 0.0

            if trip_state.in_trip:
                trip_state.distance_km += segment_distance
                elapsed_minutes = (
                    (now - trip_state.start_time).total_seconds() / 60 if trip_state.start_time else 0
                )
                if distance_from_home < 0.45 and elapsed_minutes >= 5 and trip_state.distance_km >= 1.5:
                    fuel = max(0.3, round(trip_state.distance_km * self.rng.uniform(0.07, 0.14), 2))
                    db.add(
                        models.Trip(
                            vehicle_id=vehicle.id,
                            start_lat=trip_state.start_lat,
                            start_lon=trip_state.start_lon,
                            end_lat=state.lat,
                            end_lon=state.lon,
                            start_time=trip_state.start_time or now,
                            end_time=now,
                            distance_km=round(trip_state.distance_km, 2),
                            fuel_used_liters=fuel,
                        )
                    )
                    db.commit()
                    trip_state.in_trip = False
                    trip_state.start_time = None
                    trip_state.distance_km = 0.0

            location = crud.create_location(
                db=db,
                vehicle_id=vehicle.id,
                lat=round(state.lat, 6),
                lon=round(state.lon, 6),
                speed=round(state.speed, 2),
                heading=round(state.heading, 2),
                timestamp=now,
            )

            state.last_speed = state.speed

            await self.ws_manager.broadcast(
                {
                    "type": "location_update",
                    "data": {
                        "vehicle_id": vehicle.id,
                        "plate": vehicle.plate,
                        "driver_name": vehicle.driver_name,
                        "type": vehicle.type,
                        "status": "moving" if state.speed > 4 else "idle",
                        "lat": location.lat,
                        "lon": location.lon,
                        "speed": location.speed,
                        "heading": location.heading,
                        "timestamp": location.timestamp.isoformat(),
                    },
                }
            )

            speed_limit = vehicle.speed_limit_kmh or settings.anomaly_speed_threshold
            if state.speed > speed_limit:
                msg = f"Speed limit exceeded for {vehicle.plate}: {state.speed:.1f} km/h > {speed_limit:.0f} km/h"
                alert = crud.create_alert(db, vehicle.id, "speeding", msg)
                await self.ws_manager.broadcast(
                    {
                        "type": "alert",
                        "data": {
                            "id": alert.id,
                            "vehicle_id": alert.vehicle_id,
                            "alert_type": alert.type,
                            "message": alert.message,
                            "timestamp": alert.timestamp.isoformat(),
                            "resolved": alert.resolved,
                        },
                    }
                )

            if (
                vehicle.geofence_center_lat is not None
                and vehicle.geofence_center_lon is not None
                and vehicle.geofence_radius_km is not None
            ):
                distance = self._haversine_km(
                    state.lat,
                    state.lon,
                    vehicle.geofence_center_lat,
                    vehicle.geofence_center_lon,
                )
                if distance > vehicle.geofence_radius_km:
                    msg = (
                        f"Geofence breach for {vehicle.plate}: "
                        f"{distance:.2f} km outside allowed radius {vehicle.geofence_radius_km:.2f} km"
                    )
                    alert = crud.create_alert(db, vehicle.id, "geofence", msg)
                    await self.ws_manager.broadcast(
                        {
                            "type": "alert",
                            "data": {
                                "id": alert.id,
                                "vehicle_id": alert.vehicle_id,
                                "alert_type": alert.type,
                                "message": alert.message,
                                "timestamp": alert.timestamp.isoformat(),
                                "resolved": alert.resolved,
                            },
                        }
                    )

        await self.ws_manager.broadcast({"type": "heartbeat", "data": {"timestamp": now.isoformat()}})

    async def run_forever(self, db_factory) -> None:
        while True:
            try:
                db = db_factory()
                self.tick_count = getattr(self, "tick_count", 0) + 1
                await self.tick(db)
                db.close()
            except Exception:
                await asyncio.sleep(1)
            await asyncio.sleep(
                self.rng.uniform(
                    settings.simulation_interval_min_seconds,
                    settings.simulation_interval_max_seconds,
                )
            )
