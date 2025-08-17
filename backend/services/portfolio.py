from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime

from backend.models.models import Portfolio, Holding
from backend.schemas.schemas import PortfolioCreate, HoldingCreate

class PortfolioService:
    @staticmethod
    def create_portfolio(db: Session, portfolio: PortfolioCreate, user_id: int) -> Portfolio:
        db_portfolio = Portfolio(
            name=portfolio.name,
            user_id=user_id
        )
        db.add(db_portfolio)
        db.commit()
        db.refresh(db_portfolio)
        return db_portfolio

    @staticmethod
    def get_portfolios(db: Session, user_id: int) -> List[Portfolio]:
        return db.query(Portfolio).filter(Portfolio.user_id == user_id).all()

    @staticmethod
    def get_portfolio(db: Session, portfolio_id: int, user_id: int) -> Optional[Portfolio]:
        return db.query(Portfolio).filter(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == user_id
        ).first()

    @staticmethod
    def add_holding(db: Session, holding: HoldingCreate, portfolio_id: int, user_id: int) -> Holding:
        # Verify portfolio ownership
        portfolio = PortfolioService.get_portfolio(db, portfolio_id, user_id)
        if not portfolio:
            raise HTTPException(status_code=404, detail="Portfolio not found")

        # Check if holding already exists
        existing_holding = db.query(Holding).filter(
            Holding.portfolio_id == portfolio_id,
            Holding.symbol == holding.symbol
        ).first()

        if existing_holding:
            # Update existing holding
            total_value = (existing_holding.quantity * existing_holding.average_price) + \
                         (holding.quantity * holding.average_price)
            new_quantity = existing_holding.quantity + holding.quantity
            existing_holding.average_price = total_value / new_quantity if new_quantity > 0 else 0
            existing_holding.quantity = new_quantity
            existing_holding.last_updated = datetime.utcnow()
            db.commit()
            db.refresh(existing_holding)
            return existing_holding
        else:
            # Create new holding
            db_holding = Holding(
                portfolio_id=portfolio_id,
                symbol=holding.symbol,
                quantity=holding.quantity,
                average_price=holding.average_price
            )
            db.add(db_holding)
            db.commit()
            db.refresh(db_holding)
            return db_holding

    @staticmethod
    def update_holding(db: Session, holding_id: int, holding: HoldingCreate, user_id: int) -> Holding:
        db_holding = db.query(Holding).join(Portfolio).filter(
            Holding.id == holding_id,
            Portfolio.user_id == user_id
        ).first()

        if not db_holding:
            raise HTTPException(status_code=404, detail="Holding not found")

        db_holding.quantity = holding.quantity
        db_holding.average_price = holding.average_price
        db_holding.last_updated = datetime.utcnow()

        db.commit()
        db.refresh(db_holding)
        return db_holding

    @staticmethod
    def delete_holding(db: Session, holding_id: int, user_id: int) -> bool:
        db_holding = db.query(Holding).join(Portfolio).filter(
            Holding.id == holding_id,
            Portfolio.user_id == user_id
        ).first()

        if not db_holding:
            raise HTTPException(status_code=404, detail="Holding not found")

        db.delete(db_holding)
        db.commit()
        return True

    @staticmethod
    def delete_portfolio(db: Session, portfolio_id: int, user_id: int) -> bool:
        db_portfolio = PortfolioService.get_portfolio(db, portfolio_id, user_id)
        if not db_portfolio:
            raise HTTPException(status_code=404, detail="Portfolio not found")

        db.delete(db_portfolio)
        db.commit()
        return True
