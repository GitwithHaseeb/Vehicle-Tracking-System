from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.auth import get_current_user
from app.database import get_db
from app.websocket_manager import WebSocketManager

router = APIRouter(prefix="/alerts", tags=["alerts"])

ws_manager: WebSocketManager | None = None


def set_ws_manager(manager: WebSocketManager) -> None:
    global ws_manager
    ws_manager = manager


@router.get("", response_model=list[schemas.AlertOut])
def get_alerts(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return crud.list_alerts(db, unresolved_only=False, owner_id=current_user.id)


@router.get("/unresolved", response_model=list[schemas.AlertOut])
def get_unresolved_alerts(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return crud.list_alerts(db, unresolved_only=True, owner_id=current_user.id)


@router.patch("/{alert_id}/resolve", response_model=schemas.ResolveAlertResponse)
async def resolve_alert(alert_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    allowed_ids = {item.id for item in crud.list_alerts(db, unresolved_only=False, owner_id=current_user.id)}
    if alert_id not in allowed_ids:
        raise HTTPException(status_code=404, detail="Alert not found")
    resolved = crud.resolve_alert(db, alert_id)
    if not resolved:
        raise HTTPException(status_code=404, detail="Alert not found")
    if ws_manager:
        await ws_manager.broadcast(
            {
                "type": "resolved_alert",
                "data": {"id": resolved.id, "vehicle_id": resolved.vehicle_id, "resolved": True},
            }
        )
    return schemas.ResolveAlertResponse(success=True)
