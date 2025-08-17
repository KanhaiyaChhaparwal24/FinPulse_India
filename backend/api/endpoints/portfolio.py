from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.database import get_db
from backend.services.auth import AuthService
from backend.services.portfolio import PortfolioService
from backend.services.market_data import MarketDataService
from backend.models.models import User
from backend.schemas.schemas import (
    Portfolio, PortfolioCreate,
    Holding, HoldingCreate
)

router = APIRouter()
market_data = MarketDataService()

@router.post("/", response_model=Portfolio)
async def create_portfolio(
    portfolio: PortfolioCreate,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new portfolio"""
    return PortfolioService.create_portfolio(db, portfolio, current_user.id)

@router.get("/", response_model=List[Portfolio])
async def get_portfolios(
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get all portfolios for the current user"""
    return PortfolioService.get_portfolios(db, current_user.id)

@router.get("/{portfolio_id}", response_model=Portfolio)
async def get_portfolio(
    portfolio_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific portfolio with current market values"""
    portfolio = PortfolioService.get_portfolio(db, portfolio_id, current_user.id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return portfolio

@router.post("/{portfolio_id}/holdings", response_model=Holding)
async def add_holding(
    portfolio_id: int,
    holding: HoldingCreate,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new holding to a portfolio"""
    return PortfolioService.add_holding(db, holding, portfolio_id, current_user.id)

@router.put("/holdings/{holding_id}", response_model=Holding)
async def update_holding(
    holding_id: int,
    holding: HoldingCreate,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Update an existing holding"""
    return PortfolioService.update_holding(db, holding_id, holding, current_user.id)

@router.delete("/holdings/{holding_id}")
async def delete_holding(
    holding_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a holding from a portfolio"""
    return {"success": PortfolioService.delete_holding(db, holding_id, current_user.id)}

@router.delete("/{portfolio_id}")
async def delete_portfolio(
    portfolio_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a portfolio"""
    return {"success": PortfolioService.delete_portfolio(db, portfolio_id, current_user.id)}

@router.get("/{portfolio_id}/summary")
async def get_portfolio_summary(
    portfolio_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get portfolio summary with current market values and performance metrics"""
    portfolio = PortfolioService.get_portfolio(db, portfolio_id, current_user.id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    total_investment = 0
    current_value = 0
    holdings_summary = []

    for holding in portfolio.holdings:
        # Get current market price
        quote = await market_data.get_quote(holding.symbol)
        current_price = quote["price"]
        
        holding_investment = holding.quantity * holding.average_price
        holding_current_value = holding.quantity * current_price
        holding_profit_loss = holding_current_value - holding_investment
        holding_profit_loss_pct = (holding_profit_loss / holding_investment * 100) if holding_investment > 0 else 0

        holdings_summary.append({
            "symbol": holding.symbol,
            "quantity": holding.quantity,
            "average_price": holding.average_price,
            "current_price": current_price,
            "investment": holding_investment,
            "current_value": holding_current_value,
            "profit_loss": holding_profit_loss,
            "profit_loss_percentage": holding_profit_loss_pct
        })

        total_investment += holding_investment
        current_value += holding_current_value

    total_profit_loss = current_value - total_investment
    total_profit_loss_pct = (total_profit_loss / total_investment * 100) if total_investment > 0 else 0

    return {
        "portfolio_id": portfolio.id,
        "name": portfolio.name,
        "total_investment": total_investment,
        "current_value": current_value,
        "total_profit_loss": total_profit_loss,
        "total_profit_loss_percentage": total_profit_loss_pct,
        "holdings": holdings_summary
    }
