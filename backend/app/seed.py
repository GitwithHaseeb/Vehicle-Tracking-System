from datetime import datetime, timedelta
from random import Random

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.auth import hash_password


def _generate_historical_trips(db: Session, vehicles: list[models.Vehicle]) -> None:
    existing_trips = db.scalar(select(models.Trip.id).limit(1))
    if existing_trips:
        return

    rng = Random()
    now = datetime.utcnow()
    # Create richer historical data with varied times, distances, and fuel usage.
    for _ in range(180):
        vehicle = vehicles[rng.randint(0, len(vehicles) - 1)]
        days_ago = rng.randint(1, 30)
        start_time = now - timedelta(
            days=days_ago,
            hours=rng.randint(0, 23),
            minutes=rng.randint(0, 59),
        )
        duration_minutes = rng.randint(12, 170)
        end_time = start_time + timedelta(minutes=duration_minutes)

        start_lat = 31.30 + rng.random() * 0.45
        start_lon = 74.00 + rng.random() * 0.60
        end_lat = 31.30 + rng.random() * 0.45
        end_lon = 74.00 + rng.random() * 0.60

        avg_speed = rng.uniform(25, 95)
        distance = round(max(2.0, (avg_speed * duration_minutes) / 60), 2)
        efficiency = rng.uniform(7.5, 15.0)  # km per liter
        fuel = round(max(0.3, distance / efficiency), 2)

        db.add(
            models.Trip(
                vehicle_id=vehicle.id,
                start_lat=start_lat,
                start_lon=start_lon,
                end_lat=end_lat,
                end_lon=end_lon,
                start_time=start_time,
                end_time=end_time,
                distance_km=distance,
                fuel_used_liters=fuel,
            )
        )
        db.add(
            models.Location(
                vehicle_id=vehicle.id,
                lat=end_lat,
                lon=end_lon,
                speed=round(rng.uniform(8, 110), 2),
                heading=round(rng.uniform(0, 360), 2),
                timestamp=end_time,
            )
        )
    db.commit()


def seed_initial_data(db: Session) -> None:
    demo_people = [
        ("Zain Ahmed", "zain123", "zain123@gmail.com", "Zain123", "LEA125", "Honda City", "White", "Lahore", "Pakistan", "12", "B", "Model Town"),
        ("Haseeb Khan", "haseebk", "haseebk@gmail.com", "Haseeb123", "LHR201", "Toyota Corolla", "Black", "Lahore", "Pakistan", "45", "C", "Johar Town"),
        ("Ghania Noor", "ghania", "ghania@gmail.com", "Ghania123", "ISB332", "Suzuki Swift", "Red", "Islamabad", "Pakistan", "8", "F-10", "Street 21"),
        ("Ahsan Ali", "ahsan", "ahsan@gmail.com", "Ahsan123", "KHI884", "Kia Sportage", "Gray", "Karachi", "Pakistan", "102", "DHA", "Phase 6"),
        ("Faiz Hassan", "faizh", "faizh@gmail.com", "Faiz123", "RWP991", "Honda Civic", "Blue", "Rawalpindi", "Pakistan", "77", "B", "Satellite Town"),
        ("Shaheer Raza", "shaheer", "shaheer@gmail.com", "Shaheer123", "FSD310", "MG HS", "White", "Faisalabad", "Pakistan", "19", "A", "People Colony"),
        ("Areeba Malik", "areeba", "areeba@gmail.com", "Areeba123", "LHR772", "Toyota Yaris", "Silver", "Lahore", "Pakistan", "91", "E", "Gulberg"),
        ("Maham Fatima", "maham", "maham@gmail.com", "Maham123", "ISB145", "Hyundai Elantra", "Black", "Islamabad", "Pakistan", "55", "G-11", "Street 4"),
        ("Iqra Javed", "iqra", "iqra@gmail.com", "Iqra1234", "KHI410", "Suzuki Alto", "White", "Karachi", "Pakistan", "44", "A", "North Nazimabad"),
        ("Usman Tariq", "usman", "usman@gmail.com", "Usman123", "LHE527", "Honda BR-V", "Blue", "Lahore", "Pakistan", "63", "D", "Wapda Town"),
        ("Hamza Qureshi", "hamza", "hamza@gmail.com", "Hamza123", "MTN712", "Toyota Fortuner", "Black", "Multan", "Pakistan", "10", "G", "Cantt"),
        ("Muneeba Asif", "muneeba", "muneeba@gmail.com", "Muneeba123", "GUJ918", "Kia Picanto", "Red", "Gujranwala", "Pakistan", "23", "C", "DC Colony"),
        ("Sana Imran", "sana", "sana@gmail.com", "Sana1234", "SKT101", "Suzuki Cultus", "White", "Sialkot", "Pakistan", "18", "B", "Cantt"),
        ("Bilal Saeed", "bilal", "bilal@gmail.com", "Bilal123", "ATK640", "Honda Accord", "Gray", "Attock", "Pakistan", "7", "A", "Civil Lines"),
        ("Nimra Shah", "nimra", "nimra@gmail.com", "Nimra123", "PEW275", "Toyota Prius", "Silver", "Peshawar", "Pakistan", "38", "F", "University Town"),
        ("Daniyal Noor", "daniyal", "daniyal@gmail.com", "Daniyal123", "LHR654", "Audi A4", "Black", "Lahore", "Pakistan", "54", "H", "DHA Phase 5"),
        ("Saad Younas", "saad", "saad@gmail.com", "Saad1234", "ISB204", "BMW 3 Series", "White", "Islamabad", "Pakistan", "29", "E-11", "Main Avenue"),
        ("Hira Abbas", "hira", "hira@gmail.com", "Hira1234", "KHI609", "Toyota Vitz", "Blue", "Karachi", "Pakistan", "111", "Gulshan", "Block 7"),
        ("Rehan Jamil", "rehan", "rehan@gmail.com", "Rehan123", "LHE843", "Suzuki WagonR", "Gray", "Lahore", "Pakistan", "22", "F", "Township"),
        ("Aiman Khalid", "aiman", "aiman@gmail.com", "Aiman123", "RWP712", "Honda City", "White", "Rawalpindi", "Pakistan", "39", "C", "Bahria Town"),
    ]

    existing_emails = {
        email for email in db.scalars(select(models.User.email)).all()
    }
    users: list[models.User] = []
    vehicles: list[models.Vehicle] = []
    for full_name, username, email, password, plate, vehicle_name, color, city, country, house_no, block, area in demo_people:
        if email in existing_emails:
            continue
        user = models.User(
            full_name=full_name,
            username=username,
            email=email,
            city=city,
            country=country,
            house_no=house_no,
            block=block,
            area=area,
            password_hash=hash_password(password),
        )
        db.add(user)
        users.append(user)

    db.commit()
    for user in users:
        db.refresh(user)

    all_vehicles = list(db.scalars(select(models.Vehicle)).all())

    for full_name, username, email, _, plate, vehicle_name, color, city, country, house_no, block, area in demo_people:
        user = db.scalars(select(models.User).where(models.User.email == email)).first()
        if not user:
            continue
        user.city = city
        user.country = country
        user.house_no = house_no
        user.block = block
        user.area = area
        db.add(user)
        has_vehicle = db.scalar(select(models.Vehicle.id).where(models.Vehicle.owner_id == user.id).limit(1))
        if has_vehicle:
            continue
        vehicle = models.Vehicle(
            plate=plate,
            vehicle_name=vehicle_name,
            color=color,
            driver_name=full_name,
            type=vehicle_name,
            owner_id=user.id,
            status="active",
        )
        db.add(vehicle)
        vehicles.append(vehicle)
    db.commit()
    for vehicle in vehicles:
        db.refresh(vehicle)

    # Ensure trip generation works both for fresh DB and already-seeded DB.
    if not vehicles:
        vehicles = all_vehicles
    if not vehicles:
        return

    _generate_historical_trips(db, vehicles)
