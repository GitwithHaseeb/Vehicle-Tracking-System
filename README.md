# Vehicle Tracking System (AI/ML + Real-Time)

A production-style vehicle tracking platform with secure multi-user access, live map telemetry, AI-powered insights, and analytics/reporting.

## Overview

This project allows users to:
- create an account and register one or more cars
- provide address details (house no, block, area, city, country)
- track their own vehicles in real time on map
- receive speed/geofence-based alerts
- configure per-car limits and notification preferences
- export monthly PDF reports

The system is built with **FastAPI + React + SQLite** and includes **ML models** for ETA, anomaly detection, and driver behavior scoring.

---

## Core Features

- **Authentication & Ownership**
  - Signup/Login (`email` or `username`)
  - User-scoped data isolation (only your cars, trips, alerts)
  - Address-aware profile data for each account
- **Vehicle Management**
  - Add/update/delete vehicles
  - Per-car settings: speed limit and geofence
- **Real-Time Tracking**
  - WebSocket stream with live location updates
  - City-based simulation (Pakistan-focused demo)
  - Dynamic trip lifecycle: trip completes when car leaves home zone and returns
- **Alerts**
  - Speed alerts (trigger when current speed exceeds the car’s configured speed limit)
  - Geofence breach alerts (if geofence is configured)
  - Resolve alerts from UI
- **Analytics**
  - Cards + charts (distance, fuel, behavior)
  - Monthly PDF report export
- **Settings**
  - Notification toggles: Email, SMS, Push
- **AI/ML**
  - ETA prediction (regression)
  - Anomaly detection (IsolationForest)
  - Driver behavior scoring (KMeans)

---

## Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, Alembic, scikit-learn, reportlab
- **Frontend**: React + TypeScript + Vite, Tailwind CSS, Zustand, React Query, Recharts, Leaflet
- **Database**: SQLite
- **Model Artifacts**: joblib

---

## Project Structure

```text
vehicle-tracking-system/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── auth.py
│   │   ├── seed.py
│   │   ├── simulation.py
│   │   ├── websocket_manager.py
│   │   ├── ml_models/
│   │   └── routers/
│   ├── alembic/
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
├── frontend/
│   ├── src/
│   ├── package.json
│   └── .env.example
├── generate_ieee_report.py
└── README.md
```

---

## Quick Start

### 1) Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
python run.py
```

Backend:
- API: [http://localhost:8000](http://localhost:8000)
- Swagger Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2) Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

Frontend (default): [http://localhost:5173](http://localhost:5173)  
If busy, Vite auto-selects next port (e.g. `5174`, `5175`).

---

## Environment Variables (Backend)

From `backend/.env`:

- `DATABASE_URL=sqlite:///./vehicle_tracking.db`
- `SIMULATION_INTERVAL_MIN_SECONDS=2`
- `SIMULATION_INTERVAL_MAX_SECONDS=5`
- `SIMULATION_BOUNDS_MIN_LAT=31.40`
- `SIMULATION_BOUNDS_MAX_LAT=31.66`
- `SIMULATION_BOUNDS_MIN_LON=74.18`
- `SIMULATION_BOUNDS_MAX_LON=74.45`
- `ANOMALY_SPEED_THRESHOLD=150`

Note: active speed alerting is now per-car via `speed_limit_kmh` (fallback to threshold).

---

## API Reference (Key Endpoints)

### Auth
- `POST /api/auth/signup`
- `POST /api/auth/login`
- `GET /api/auth/me`

### Vehicles
- `GET /api/vehicles`
- `POST /api/vehicles`
- `PUT /api/vehicles/{vehicle_id}`
- `DELETE /api/vehicles/{vehicle_id}`

### Trips & Alerts
- `GET /api/trips`
- `POST /api/trips`
- `GET /api/alerts/unresolved`
- `PATCH /api/alerts/{alert_id}/resolve`

### Settings
- `GET /api/settings/notifications`
- `PATCH /api/settings/notifications`

### ML + Analytics
- `POST /api/predict/eta`
- `POST /api/detect/anomaly`
- `POST /api/score/driver`
- `POST /api/train`
- `GET /api/analytics/overview`
- `GET /api/analytics/charts`
- `GET /api/analytics/report/monthly.pdf`

### WebSocket
- `GET /ws/tracking`

---

## WebSocket Event Types

- `snapshot`
- `location_update`
- `alert`
- `resolved_alert`
- `heartbeat`

---

## Product Modules Added

- **Add Car** on live dashboard
- **Settings Page**
  - notification toggles (email/sms/push)
  - per-car speed limit update
  - geofence center/radius update
- **Monthly PDF Export**
  - button in Analytics page
  - downloaded from backend report endpoint
- **Dynamic Trip Algorithm**
  - vehicle departs from home area -> moves outside -> returns home
  - system auto-creates completed trip with distance and fuel

## Signup Form Fields

- Full Name
- Username
- Email
- Password
- Car Number
- Vehicle Name
- Vehicle Color
- City
- Country
- House No
- Block
- Area / Locality

---

## Demo Credentials (Seeded)

| Name | Email | Password | City | Vehicle |
|---|---|---|---|---|
| Zain Ahmed | `zain123@gmail.com` | `Zain123` | Lahore | Honda City (`LEA125`) |
| Haseeb Khan | `haseebk@gmail.com` | `Haseeb123` | Lahore | Toyota Corolla |
| Ghania Noor | `ghania@gmail.com` | `Ghania123` | Islamabad | Suzuki Swift |
| Ahsan Ali | `ahsan@gmail.com` | `Ahsan123` | Karachi | Kia Sportage |
| Faiz Hassan | `faizh@gmail.com` | `Faiz123` | Rawalpindi | Honda Civic |
| Shaheer Raza | `shaheer@gmail.com` | `Shaheer123` | Faisalabad | MG HS |
| Areeba Malik | `areeba@gmail.com` | `Areeba123` | Lahore | Toyota Yaris |
| Maham Fatima | `maham@gmail.com` | `Maham123` | Islamabad | Hyundai Elantra |
| Iqra Javed | `iqra@gmail.com` | `Iqra1234` | Karachi | Suzuki Alto |
| Usman Tariq | `usman@gmail.com` | `Usman123` | Lahore | Honda BR-V |
| Hamza Qureshi | `hamza@gmail.com` | `Hamza123` | Multan | Toyota Fortuner |
| Muneeba Asif | `muneeba@gmail.com` | `Muneeba123` | Gujranwala | Kia Picanto |
| Sana Imran | `sana@gmail.com` | `Sana1234` | Sialkot | Suzuki Cultus |
| Bilal Saeed | `bilal@gmail.com` | `Bilal123` | Attock | Honda Accord |
| Nimra Shah | `nimra@gmail.com` | `Nimra123` | Peshawar | Toyota Prius |
| Daniyal Noor | `daniyal@gmail.com` | `Daniyal123` | Lahore | Audi A4 |
| Saad Younas | `saad@gmail.com` | `Saad1234` | Islamabad | BMW 3 Series |
| Hira Abbas | `hira@gmail.com` | `Hira1234` | Karachi | Toyota Vitz |
| Rehan Jamil | `rehan@gmail.com` | `Rehan123` | Lahore | Suzuki WagonR |
| Aiman Khalid | `aiman@gmail.com` | `Aiman123` | Rawalpindi | Honda City |

---

## AI/ML Notes

- Models are trained on synthetic data and persisted with `joblib`.
- Pipeline is demonstration-focused (correct workflow over high real-world accuracy).
- Retraining can be triggered via `/api/train`.

---

## Troubleshooting

- If frontend looks tiny/zoomed out, press **Ctrl + 0** to reset browser zoom.
- If WebSocket disconnects, frontend reconnects automatically.
- If ports are busy, Vite and/or backend may move to next available port.
- If schema changes were added, run `alembic upgrade head` again.

---

## Production Hardening Checklist

- Restrict CORS to trusted domains
- Use secure JWT strategy with refresh tokens
- Add rate limiting + brute-force protection on auth routes
- Use Postgres for production DB
- Add centralized logging/monitoring and backup strategy
- Deploy behind reverse proxy with HTTPS

---

## License

For academic and demonstration use. Add your preferred license before public release.
