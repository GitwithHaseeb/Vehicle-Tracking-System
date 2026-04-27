# 🚗 Vehicle Tracking System with AI/ML Models

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![React](https://img.shields.io/badge/React-18.2-61dafb)

A **production‑ready** full‑stack vehicle tracking platform that combines real‑time GPS simulation, an interactive map dashboard, and **three integrated AI/ML models** for ETA prediction, anomaly detection, and driver behavior scoring.

---

## ✨ Features

### 🗺️ Live Tracking
- Real‑time vehicle positions on a Leaflet map
- WebSocket updates (every 2‑5 seconds)
- Vehicle cards with speed, status, and last update

### 🤖 AI/ML Models
| Model | Purpose |
|-------|---------|
| **ETA Prediction** | Estimate arrival time to any destination using regression |
| **Anomaly Detection** | Detect speeding, harsh braking, or route deviation |
| **Driver Behavior Scoring** | Classify driving as Eco / Normal / Aggressive |

### 📊 Analytics Dashboard
- Fuel consumption charts (last 7 days)
- Distance travelled per day
- Driver behavior pie chart
- Trip history table with filters

### 🔔 Alerts System
- Real‑time notifications for anomalies
- Alert history with resolve option

### 🎨 Professional UI
- Dark / Light mode toggle
- Responsive layout (Tailwind CSS)
- WebSocket connection status indicator

---

## 🛠️ Tech Stack

| Layer       | Technologies |
|-------------|--------------|
| **Backend** | Python, FastAPI, SQLAlchemy, WebSockets, scikit‑learn, joblib |
| **Frontend**| React, TypeScript, Vite, Tailwind CSS, Leaflet, Recharts, Zustand |
| **Database**| SQLite (with Alembic migrations) |
| **Real‑time**| WebSockets + background simulation thread |

---

## 📁 Project Structure
vehicle_tracking/
├── backend/
│ ├── app/
│ │ ├── main.py # FastAPI entry point
│ │ ├── database.py # SQLAlchemy setup
│ │ ├── models.py # SQLite tables
│ │ ├── simulation.py # Fake GPS generator
│ │ ├── ml_models/ # AI/ML models
│ │ ├── routers/ # REST endpoints
│ │ └── websocket_manager.py # WebSocket handler
│ ├── requirements.txt
│ └── run.py
├── frontend/
│ ├── src/
│ │ ├── components/
│ │ ├── pages/
│ │ ├── services/ # API + WebSocket
│ │ └── store/ # Zustand state
│ ├── package.json
│ └── tailwind.config.js
└── README.md

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn

### Installation

#### 1. Clone the repository
```bash
git clone https://github.com/your-username/vehicle-tracking-system.git
cd vehicle-tracking-system
cd backend
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ../frontend
npm install
cd backend
uvicorn app.main:app --reload --port 8000
cd frontend
npm run dev
Open your browser at http://localhost:5173
