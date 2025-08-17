from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from backend.database import get_db
from backend.services.auth import AuthService
from backend.services.watchlist import WatchlistService
from backend.services.market_data import MarketDataService
from backend.models.models import User
from backend.schemas.schemas import Watchlist, WatchlistCreate

router = APIRouter()
market_data = MarketDataService()

@router.post("/", response_model=Watchlist)
async def create_watchlist(
    watchlist: WatchlistCreate,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new watchlist"""
    return WatchlistService.create_watchlist(db, watchlist, current_user.id)

@router.get("/", response_model=List[Watchlist])
async def get_watchlists(
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get all watchlists for the current user"""
    return WatchlistService.get_watchlists(db, current_user.id)

@router.get("/{watchlist_id}", response_model=Watchlist)
async def get_watchlist(
    watchlist_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific watchlist"""
    watchlist = WatchlistService.get_watchlist(db, watchlist_id, current_user.id)
    if not watchlist:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    return watchlist

@router.post("/{watchlist_id}/symbols/{symbol}")
async def add_symbol(
    watchlist_id: int,
    symbol: str,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Add a symbol to a watchlist"""
    return WatchlistService.add_symbol(db, watchlist_id, symbol, current_user.id)

@router.delete("/{watchlist_id}/symbols/{symbol}")
async def remove_symbol(
    watchlist_id: int,
    symbol: str,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a symbol from a watchlist"""
    return {"success": WatchlistService.remove_symbol(db, watchlist_id, symbol, current_user.id)}

@router.delete("/{watchlist_id}")
async def delete_watchlist(
    watchlist_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a watchlist"""
    return {"success": WatchlistService.delete_watchlist(db, watchlist_id, current_user.id)}

@router.get("/{watchlist_id}/quotes")
async def get_watchlist_quotes(
    watchlist_id: int,
    current_user: User = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get real-time quotes for all symbols in a watchlist"""
    watchlist = WatchlistService.get_watchlist(db, watchlist_id, current_user.id)
    if not watchlist:
        raise HTTPException(status_code=404, detail="Watchlist not found")

    quotes = []
    for item in watchlist.symbols:
        try:
            quote = await market_data.get_quote(item.symbol)
            quotes.append({
                "symbol": item.symbol,
                "price": quote["price"],
                "change": quote["change"],
                "change_percent": quote["change_percent"],
                "volume": quote["volume"],
                "high": quote["high"],
                "low": quote["low"]
            })
        except Exception as e:
            quotes.append({
                "symbol": item.symbol,
                "error": str(e)
            })

    return {
        "watchlist_id": watchlist.id,
        "name": watchlist.name,
        "quotes": quotes
    }
