from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.event import Event
from app.models.menu import Menu

class Vote(Base):
    __tablename__ = "votes"

    vote_id: int = Column(Integer, primary_key=True, index=True)  # type: ignore
    event_id: int = Column(Integer, ForeignKey("events.event_id"), nullable=False)  # type: ignore
    menu_id: int = Column(Integer, ForeignKey("menus.id"), nullable=False)  # type: ignore

    # Relationships
    event: Event = relationship("Event")  # type: ignore
    menu: Menu = relationship("Menu")  # type: ignore
