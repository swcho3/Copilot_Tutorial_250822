from sqlalchemy.orm import Session
from app.models.event import Event

class EventRepository:
    def create_event(self, db: Session, name: str) -> Event:
        """Create a new event in the database.

        Args:
            db (Session): The database session
            name (str): The name of the event

        Returns:
            Event: The created event
        """
        db_event = Event(name=name)
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        return db_event

    def get_events(self, db: Session) -> list[Event]:
        """Get all events from the database.

        Args:
            db (Session): The database session

        Returns:
            list[Event]: List of all events
        """
        return db.query(Event).all()
