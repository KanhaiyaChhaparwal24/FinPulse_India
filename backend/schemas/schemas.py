from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Portfolio schemas
class PortfolioBase(BaseModel):
    name: str

class PortfolioCreate(PortfolioBase):
    pass

class Portfolio(PortfolioBase):
    id: int
    user_id: int
    created_at: datetime
    holdings: List['Holding'] = []

    class Config:
        from_attributes = True

# Holding schemas
class HoldingBase(BaseModel):
    symbol: str
    quantity: float
    average_price: float

class HoldingCreate(HoldingBase):
    pass

class Holding(HoldingBase):
    id: int
    portfolio_id: int
    created_at: datetime
    last_updated: datetime

    class Config:
        from_attributes = True

# Watchlist schemas
class WatchlistBase(BaseModel):
    name: str

class WatchlistCreate(WatchlistBase):
    pass

class WatchlistItem(BaseModel):
    id: int
    symbol: str
    added_at: datetime

    class Config:
        from_attributes = True

class Watchlist(WatchlistBase):
    id: int
    user_id: int
    created_at: datetime
    symbols: List[WatchlistItem] = []

    class Config:
        from_attributes = True

# Alert schemas
class AlertBase(BaseModel):
    symbol: str
    alert_type: str
    condition: str
    value: float

class AlertCreate(AlertBase):
    pass

class Alert(AlertBase):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    last_triggered: Optional[datetime]

    class Config:
        from_attributes = True
