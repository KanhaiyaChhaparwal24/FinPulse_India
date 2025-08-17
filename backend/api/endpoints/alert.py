from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict
import asyncio

from backend.database import get_db
from backend.services.auth import AuthService
from backend.services.alert import AlertService
from backend.models.models import User
from backend.schemas.schemas import Alert, AlertCreate

router = APIRouter()
alert_service = AlertService()

async def alert_callback(alert: Alert, message: str):
    """Callback function for when an alert is triggered"""
    # In a real application, this would:
    # 1. Send notifications (email, push, etc.)
    # 2. Update alert status in database
    # 3. Log the alert trigger
    print(f"Alert triggered: {message}")  # For demonstration
    # TODO: Implement proper notification system

@router.post("/", response_model=Alert)
async def create_alert(
    alert: AlertCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new alert"""
    db_alert = AlertService.create_alert(db, alert, current_user.id)
    
    # Start monitoring the alert in the background
    background_tasks.add_task(
        alert_service.start_monitoring,
        db_alert,
        alert_callback
    )
    
    return db_alert

@router.get("/", response_model=List[Alert])
async def get_alerts(
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get all alerts for the current user"""
    return AlertService.get_alerts(db, current_user.id)

@router.get("/{alert_id}", response_model=Alert)
async def get_alert(
    alert_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific alert"""
    alert = AlertService.get_alert(db, alert_id, current_user.id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert

@router.put("/{alert_id}", response_model=Alert)
async def update_alert(
    alert_id: int,
    alert: AlertCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Update an existing alert"""
    # Stop existing monitoring
    alert_service.stop_monitoring(alert_id)
    
    # Update the alert
    updated_alert = AlertService.update_alert(db, alert_id, alert, current_user.id)
    
    # Restart monitoring with new conditions
    background_tasks.add_task(
        alert_service.start_monitoring,
        updated_alert,
        alert_callback
    )
    
    return updated_alert

@router.delete("/{alert_id}")
async def delete_alert(
    alert_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an alert"""
    # Stop monitoring
    alert_service.stop_monitoring(alert_id)
    
    # Delete the alert
    success = AlertService.delete_alert(db, alert_id, current_user.id)
    return {"success": success}

@router.post("/{alert_id}/toggle")
async def toggle_alert(
    alert_id: int,
    active: bool,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Toggle alert active status"""
    alert = AlertService.toggle_alert(db, alert_id, current_user.id, active)
    
    if active:
        # Start monitoring if being activated
        background_tasks.add_task(
            alert_service.start_monitoring,
            alert,
            alert_callback
        )
    else:
        # Stop monitoring if being deactivated
        alert_service.stop_monitoring(alert_id)
    
    return {"success": True, "is_active": alert.is_active}

@router.get("/status/{alert_id}")
async def get_alert_status(
    alert_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
) -> Dict:
    """Get current status of an alert"""
    alert = AlertService.get_alert(db, alert_id, current_user.id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    is_monitoring = alert_id in alert_service._running_tasks
    
    return {
        "alert_id": alert_id,
        "is_active": alert.is_active,
        "is_monitoring": is_monitoring,
        "last_triggered": alert.last_triggered,
        "symbol": alert.symbol,
        "condition": f"{alert.condition} {alert.value}"
    }
