from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.menu import Menu
from app.models.event import Event
from fastapi import HTTPException

class MenuRepository:
    def create_menu(self, db: Session, event_id: int, name: str) -> Menu:
        """Create a new menu in the database.

        Args:
            db (Session): The database session
            event_id (int): The ID of the event this menu belongs to
            name (str): The name of the menu

        Returns:
            Menu: The created menu

        Raises:
            HTTPException: If the event doesn't exist or if there's a database error
        """
        # Check if event exists
        event = db.query(Event).filter(Event.event_id == event_id).first()
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")

        # Check if menu with same name exists in this event
        existing_menu = (
            db.query(Menu)
            .filter(Menu.event_id == event_id, Menu.name == name)
            .first()
        )
        if existing_menu:
            raise HTTPException(
                status_code=400, detail="Menu with this name already exists in the event"
            )

        try:
            db_menu = Menu(event_id=event_id, name=name)
            db.add(db_menu)
            db.commit()
            db.refresh(db_menu)
            return db_menu
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Invalid event ID")

    def get_menus(self, db: Session, event_id: int) -> list[Menu]:
        """Get all menus for a specific event from the database.

        Args:
            db (Session): The database session
            event_id (int): The ID of the event to get menus for

        Returns:
            list[Menu]: List of all menus for the event

        Raises:
            HTTPException: If the event doesn't exist
        """
        # Check if event exists
        event = db.query(Event).filter(Event.event_id == event_id).first()
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")

        return db.query(Menu).filter(Menu.event_id == event_id).all()
