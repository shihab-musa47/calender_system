from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db


async def get_current_db(db: Session = Depends(get_db)) -> Session:
    """Get the current database session."""
    return db
