from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.event import Event

class Menu(Base):
    __tablename__ = "menus"

    id: int = Column(Integer, primary_key=True, index=True)  # type: ignore
    event_id: int = Column(Integer, ForeignKey("events.event_id"), nullable=False)  # type: ignore
    name: str = Column(String, nullable=False)  # type: ignore

    # Relationship to Event
    event: Event = relationship("Event", back_populates="menus")  # type: ignore
