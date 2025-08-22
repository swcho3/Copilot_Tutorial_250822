from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.event import EventCreate, Event
from app.repository.event_repository import EventRepository

router = APIRouter()
event_repository = EventRepository()

@router.post("/api/events", response_model=Event, status_code=201)
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    """
    새로운 회식 이벤트를 생성합니다.
    """
    return event_repository.create_event(db, event.name)

@router.get("/api/events", response_model=list[Event])
def list_events(db: Session = Depends(get_db)):
    """
    생성된 모든 회식 이벤트를 조회합니다.
    """
    return event_repository.get_events(db)
