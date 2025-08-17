from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime
import asyncio
from backend.models.models import Alert
from backend.schemas.schemas import AlertCreate
from backend.services.market_data import MarketDataService

class AlertService:
    def __init__(self):
        self.market_data = MarketDataService()
        self._running_tasks = {}

    @staticmethod
    def create_alert(db: Session, alert: AlertCreate, user_id: int) -> Alert:
        # Validate alert type
        valid_types = ["price", "technical", "news"]
        if alert.alert_type not in valid_types:
            raise HTTPException(status_code=400, detail=f"Alert type must be one of {valid_types}")

        # Validate condition
        valid_conditions = ["above", "below", "crosses"]
        if alert.condition not in valid_conditions:
            raise HTTPException(status_code=400, detail=f"Condition must be one of {valid_conditions}")

        db_alert = Alert(
            user_id=user_id,
            symbol=alert.symbol.upper(),
            alert_type=alert.alert_type,
            condition=alert.condition,
            value=alert.value,
            is_active=True
        )
        db.add(db_alert)
        db.commit()
        db.refresh(db_alert)
        return db_alert

    @staticmethod
    def get_alerts(db: Session, user_id: int) -> List[Alert]:
        return db.query(Alert).filter(Alert.user_id == user_id).all()

    @staticmethod
    def get_alert(db: Session, alert_id: int, user_id: int) -> Optional[Alert]:
        return db.query(Alert).filter(
            Alert.id == alert_id,
            Alert.user_id == user_id
        ).first()

    @staticmethod
    def update_alert(db: Session, alert_id: int, alert: AlertCreate, user_id: int) -> Alert:
        db_alert = AlertService.get_alert(db, alert_id, user_id)
        if not db_alert:
            raise HTTPException(status_code=404, detail="Alert not found")

        db_alert.symbol = alert.symbol.upper()
        db_alert.alert_type = alert.alert_type
        db_alert.condition = alert.condition
        db_alert.value = alert.value
        db_alert.is_active = True
        
        db.commit()
        db.refresh(db_alert)
        return db_alert

    @staticmethod
    def delete_alert(db: Session, alert_id: int, user_id: int) -> bool:
        db_alert = AlertService.get_alert(db, alert_id, user_id)
        if not db_alert:
            raise HTTPException(status_code=404, detail="Alert not found")

        db.delete(db_alert)
        db.commit()
        return True

    @staticmethod
    def toggle_alert(db: Session, alert_id: int, user_id: int, active: bool) -> Alert:
        db_alert = AlertService.get_alert(db, alert_id, user_id)
        if not db_alert:
            raise HTTPException(status_code=404, detail="Alert not found")

        db_alert.is_active = active
        db.commit()
        db.refresh(db_alert)
        return db_alert

    async def check_price_alert(self, alert: Alert) -> Optional[Dict]:
        try:
            quote = await self.market_data.get_quote(alert.symbol)
            current_price = quote["price"]

            if alert.condition == "above" and current_price > alert.value:
                return {
                    "triggered": True,
                    "message": f"{alert.symbol} price is above {alert.value} (Current: {current_price})"
                }
            elif alert.condition == "below" and current_price < alert.value:
                return {
                    "triggered": True,
                    "message": f"{alert.symbol} price is below {alert.value} (Current: {current_price})"
                }
            elif alert.condition == "crosses":
                # Implement crossing logic (requires previous price state)
                pass

        except Exception as e:
            return {
                "triggered": False,
                "error": f"Error checking price alert: {str(e)}"
            }

        return None

    async def monitor_alert(self, alert: Alert, callback) -> None:
        """Monitor a single alert continuously"""
        while True:
            if not alert.is_active:
                break

            if alert.alert_type == "price":
                result = await self.check_price_alert(alert)
                if result and result.get("triggered"):
                    await callback(alert, result["message"])
                    break

            # Add checks for other alert types here
            await asyncio.sleep(60)  # Check every minute

    async def start_monitoring(self, alert: Alert, callback) -> None:
        """Start monitoring an alert"""
        if alert.id in self._running_tasks:
            return

        task = asyncio.create_task(self.monitor_alert(alert, callback))
        self._running_tasks[alert.id] = task

    def stop_monitoring(self, alert_id: int) -> None:
        """Stop monitoring an alert"""
        if alert_id in self._running_tasks:
            self._running_tasks[alert_id].cancel()
            del self._running_tasks[alert_id]
