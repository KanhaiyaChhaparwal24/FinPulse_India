from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, Dict
from datetime import datetime

from backend.database import get_db
from backend.services.auth import AuthService
from backend.services.analytics import AnalyticsService
from backend.models.models import User, Portfolio

router = APIRouter()
analytics_service = AnalyticsService()

@router.get("/portfolio")
async def get_portfolio_analytics(
    portfolio_id: Optional[int] = None,
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive portfolio analytics"""
    return await analytics_service.get_portfolio_analytics(db, current_user.id, portfolio_id, days)

@router.get("/market")
async def get_market_analytics(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(AuthService.get_current_user)
):
    """Get overall market analytics"""
    return await analytics_service.get_market_analytics(days)

@router.get("/portfolio/{portfolio_id}/risk")
async def get_risk_metrics(
    portfolio_id: int,
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get risk metrics for a portfolio"""
    portfolio_data = await analytics_service.get_portfolio_analytics(db, current_user.id, portfolio_id, days)
    return analytics_service.get_risk_metrics(portfolio_data["portfolios"])

@router.get("/portfolio/{portfolio_id}/sectors")
async def get_sector_analytics(
    portfolio_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get sector-wise analytics for a portfolio"""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    return await analytics_service.get_sector_analytics(portfolio)

@router.get("/summary")
async def get_analytics_summary():
    """
    Return enhanced analytics summary with real sector analysis and ML insights
    """
    return await analytics_service.get_enhanced_analytics_summary()

@router.get("/sectors/performance")
async def get_sector_performance(
    days: int = Query(30, ge=1, le=365, description="Number of days for analysis")
):
    """
    Get comprehensive sector-wise performance analysis
    """
    return await analytics_service.get_sector_performance_analysis(days)

@router.get("/sectors/sentiment")
async def get_sector_sentiment():
    """
    Get AI-powered sector sentiment analysis
    """
    return await analytics_service.get_sector_sentiment_analysis()

@router.get("/ml-insights")
async def get_ml_insights(
    sectors: Optional[str] = Query(None, description="Comma-separated list of sectors to analyze"),
    days: int = Query(30, ge=1, le=365, description="Number of days for analysis")
):
    """
    Get ML-powered market insights and predictions
    """
    sector_list = sectors.split(',') if sectors else None
    return await analytics_service.get_ml_market_insights(sector_list, days)

@router.get("/heatmap")
async def get_market_heatmap():
    """
    Get market heatmap data for visualization
    """
    return await analytics_service.get_market_heatmap()

@router.get("/advanced-metrics")
async def get_advanced_metrics(
    symbols: Optional[str] = Query(None, description="Comma-separated list of symbols to analyze"),
    days: int = Query(90, ge=30, le=365, description="Number of days for analysis")
):
    """
    Get advanced technical and fundamental metrics
    """
    symbol_list = symbols.split(',') if symbols else None
    return await analytics_service.get_advanced_metrics(symbol_list, days)
