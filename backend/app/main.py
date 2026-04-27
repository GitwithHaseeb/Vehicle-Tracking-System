import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.ml_models.train import ModelRegistry
from app.routers import alerts, analytics, auth, prediction, settings as settings_router, trips, vehicles
from app.seed import seed_initial_data
from app.simulation import VehicleSimulationService
from app.websocket_manager import WebSocketManager

settings = get_settings()
ws_manager = WebSocketManager()
model_registry = ModelRegistry(Path(__file__).resolve().parent / "ml_models" / "artifacts")
sim_service = VehicleSimulationService(ws_manager=ws_manager, models_registry=model_registry)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    model_registry.ensure_models()

    db = SessionLocal()
    try:
        seed_initial_data(db)
        sim_service.initialize_vehicle_states(db)
    finally:
        db.close()

    prediction.set_registry(model_registry)
    analytics.set_registry(model_registry)
    alerts.set_ws_manager(ws_manager)

    app.state.sim_task = asyncio.create_task(sim_service.run_forever(SessionLocal))
    yield

    app.state.sim_task.cancel()
    try:
        await app.state.sim_task
    except asyncio.CancelledError:
        pass


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(vehicles.router, prefix=settings.api_prefix)
app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(trips.router, prefix=settings.api_prefix)
app.include_router(alerts.router, prefix=settings.api_prefix)
app.include_router(settings_router.router, prefix=settings.api_prefix)
app.include_router(prediction.router, prefix=settings.api_prefix)
app.include_router(analytics.router, prefix=settings.api_prefix)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.websocket("/ws/tracking")
async def tracking_socket(websocket: WebSocket):
    await ws_manager.connect(websocket)
    db = SessionLocal()
    try:
        await sim_service.emit_snapshot(db)
    finally:
        db.close()
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


def run() -> None:
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
