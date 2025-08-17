from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime

from backend.models.models import Watchlist, WatchlistItem
from backend.schemas.schemas import WatchlistCreate

class WatchlistService:
    @staticmethod
    def create_watchlist(db: Session, watchlist: WatchlistCreate, user_id: int) -> Watchlist:
        db_watchlist = Watchlist(
            name=watchlist.name,
            user_id=user_id
        )
        db.add(db_watchlist)
        db.commit()
        db.refresh(db_watchlist)
        return db_watchlist

    @staticmethod
    def get_watchlists(db: Session, user_id: int) -> List[Watchlist]:
        return db.query(Watchlist).filter(Watchlist.user_id == user_id).all()

    @staticmethod
    def get_watchlist(db: Session, watchlist_id: int, user_id: int) -> Optional[Watchlist]:
        return db.query(Watchlist).filter(
            Watchlist.id == watchlist_id,
            Watchlist.user_id == user_id
        ).first()

    @staticmethod
    def add_symbol(db: Session, watchlist_id: int, symbol: str, user_id: int) -> WatchlistItem:
        # Verify watchlist ownership
        watchlist = WatchlistService.get_watchlist(db, watchlist_id, user_id)
        if not watchlist:
            raise HTTPException(status_code=404, detail="Watchlist not found")

        # Check if symbol already exists in watchlist
        existing_item = db.query(WatchlistItem).filter(
            WatchlistItem.watchlist_id == watchlist_id,
            WatchlistItem.symbol == symbol.upper()
        ).first()

        if existing_item:
            raise HTTPException(status_code=400, detail="Symbol already in watchlist")

        # Add new symbol
        db_item = WatchlistItem(
            watchlist_id=watchlist_id,
            symbol=symbol.upper()
        )
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        return db_item

    @staticmethod
    def remove_symbol(db: Session, watchlist_id: int, symbol: str, user_id: int) -> bool:
        # Verify watchlist ownership
        watchlist = WatchlistService.get_watchlist(db, watchlist_id, user_id)
        if not watchlist:
            raise HTTPException(status_code=404, detail="Watchlist not found")

        # Find and delete the symbol
        db_item = db.query(WatchlistItem).filter(
            WatchlistItem.watchlist_id == watchlist_id,
            WatchlistItem.symbol == symbol.upper()
        ).first()

        if not db_item:
            raise HTTPException(status_code=404, detail="Symbol not found in watchlist")

        db.delete(db_item)
        db.commit()
        return True

    @staticmethod
    def delete_watchlist(db: Session, watchlist_id: int, user_id: int) -> bool:
        db_watchlist = WatchlistService.get_watchlist(db, watchlist_id, user_id)
        if not db_watchlist:
            raise HTTPException(status_code=404, detail="Watchlist not found")

        db.delete(db_watchlist)
        db.commit()
        return True
