from backend.database import get_db
from sqlalchemy.orm import Session
from fastapi import Depends

# Database dependency
def get_database() -> Session:
    return get_db()
