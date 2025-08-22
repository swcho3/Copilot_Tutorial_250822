from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base
from typing import List

class Event(Base):
    __tablename__ = "events"

    event_id: int = Column(Integer, primary_key=True, index=True)  # type: ignore
    name: str = Column(String, index=True)  # type: ignore
    
    # Relationship to menus
    menus: List["Menu"] = relationship("Menu", back_populates="event")  # type: ignore
