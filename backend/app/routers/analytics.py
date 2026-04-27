from collections import Counter, defaultdict
from datetime import datetime, timedelta
from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app import crud
from app.auth import get_current_user
from app.database import get_db
from app.ml_models.train import ModelRegistry

router = APIRouter(prefix="/analytics", tags=["analytics"])
registry: ModelRegistry | None = None


def set_registry(models_registry: ModelRegistry) -> None:
    global registry
    registry = models_registry


@router.get("/overview")
def overview(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return crud.analytics_overview_for_owner(db, current_user.id)


@router.get("/charts")
def charts(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    trips = crud.list_trips(db, owner_id=current_user.id)
    vehicles = crud.list_vehicles(db, owner_id=current_user.id)

    fuel_per_vehicle = defaultdict(float)
    distance_per_day = defaultdict(float)
    behavior_counter: Counter[str] = Counter()
    seven_days_ago = datetime.utcnow() - timedelta(days=7)

    for trip in trips:
        if trip.start_time >= seven_days_ago:
            fuel_per_vehicle[str(trip.vehicle_id)] += trip.fuel_used_liters
        distance_per_day[trip.start_time.strftime("%Y-%m-%d")] += trip.distance_km

        if registry:
            duration_hours = max((trip.end_time - trip.start_time).total_seconds() / 3600, 0.2)
            avg_speed = trip.distance_km / duration_hours
            accel_std = min(2.5, max(0.2, avg_speed / 80))
            brake_events = max(1.0, trip.distance_km / 20)
            label = registry.behavior.score(avg_speed, accel_std, brake_events)
            behavior_counter[label] += 1

    fuel_chart = [
        {"vehicle": next((v.plate for v in vehicles if v.id == int(vehicle_id)), vehicle_id), "fuel": round(value, 2)}
        for vehicle_id, value in fuel_per_vehicle.items()
    ]

    distance_chart = [
        {"date": key, "distance": round(value, 2)}
        for key, value in sorted(distance_per_day.items())[-10:]
    ]

    behavior_chart = [
        {"name": name, "value": count}
        for name, count in (behavior_counter or Counter({"Eco": 1, "Normal": 1, "Aggressive": 1})).items()
    ]

    return {
        "fuel_consumption": fuel_chart,
        "distance_per_day": distance_chart,
        "driver_behavior": behavior_chart,
    }


@router.get("/report/monthly.pdf")
def monthly_report(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    now = datetime.utcnow()
    month_start = datetime(now.year, now.month, 1)
    trips = crud.list_trips(db, owner_id=current_user.id, start_date=month_start)
    vehicles = crud.list_vehicles(db, owner_id=current_user.id)
    alerts = crud.list_alerts(db, unresolved_only=False, owner_id=current_user.id)

    total_distance = sum(item.distance_km for item in trips)
    total_fuel = sum(item.fuel_used_liters for item in trips)
    avg_speed = crud.analytics_overview_for_owner(db, current_user.id)["average_speed"]

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, "Vehicle Tracking Monthly Report")
    y -= 22
    pdf.setFont("Helvetica", 11)
    pdf.drawString(40, y, f"User: {current_user.full_name} ({current_user.email})")
    y -= 16
    pdf.drawString(40, y, f"City/Country: {current_user.city}, {current_user.country}")
    y -= 16
    pdf.drawString(40, y, f"Period: {month_start.date()} to {now.date()}")
    y -= 28

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(40, y, "Summary")
    y -= 18
    pdf.setFont("Helvetica", 11)
    pdf.drawString(40, y, f"Vehicles: {len(vehicles)}")
    y -= 14
    pdf.drawString(40, y, f"Trips: {len(trips)}")
    y -= 14
    pdf.drawString(40, y, f"Distance: {total_distance:.2f} km")
    y -= 14
    pdf.drawString(40, y, f"Fuel used: {total_fuel:.2f} L")
    y -= 14
    pdf.drawString(40, y, f"Average speed: {avg_speed:.2f} km/h")
    y -= 14
    pdf.drawString(40, y, f"Alerts generated: {len(alerts)}")
    y -= 28

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(40, y, "Vehicle Details")
    y -= 18
    pdf.setFont("Helvetica", 10)
    for vehicle in vehicles:
        if y < 70:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)
        pdf.drawString(
            40,
            y,
            f"{vehicle.vehicle_name} ({vehicle.plate}) | Type: {vehicle.type} | Speed Limit: {vehicle.speed_limit_kmh:.0f} km/h",
        )
        y -= 14

    pdf.save()
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="monthly_report.pdf"'},
    )
