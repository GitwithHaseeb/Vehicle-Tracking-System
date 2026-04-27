from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/notifications", response_model=schemas.NotificationSettingsOut)
def get_notification_settings(current_user=Depends(get_current_user)):
    return schemas.NotificationSettingsOut(
        notify_email=current_user.notify_email,
        notify_sms=current_user.notify_sms,
        notify_push=current_user.notify_push,
    )


@router.patch("/notifications", response_model=schemas.NotificationSettingsOut)
def update_notification_settings(
    payload: schemas.NotificationSettingsUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    current_user.notify_email = payload.notify_email
    current_user.notify_sms = payload.notify_sms
    current_user.notify_push = payload.notify_push
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return schemas.NotificationSettingsOut(
        notify_email=current_user.notify_email,
        notify_sms=current_user.notify_sms,
        notify_push=current_user.notify_push,
    )
