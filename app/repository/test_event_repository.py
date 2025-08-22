import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models.event import Event
from app.repository.event_repository import EventRepository
from app.models import event as event_model
import os
import sys
import pathlib

# Ensure app.models.event is imported for Base.metadata.create_all
BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
sys.path.append(str(BASE_DIR))

# SQLite 메모리 DB로 테스트
@pytest.fixture(scope="function", autouse=True)
def db_session():
    """
    각 테스트마다 새로운 메모리 DB 세션을 제공합니다.
    """
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    event_model.Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_create_event(db_session: Session):
    """
    EventRepository.create_event는 새로운 Event를 DB에 저장하고 반환해야 한다.
    """
    # Given: EventRepository 인스턴스와 이벤트 이름
    repo = EventRepository()
    event_name = "2025년 7월 회식"

    # When: create_event를 호출
    event = repo.create_event(db_session, event_name)

    # Then: 반환값이 Event 인스턴스이고, DB에 저장되어 있어야 한다
    assert isinstance(event, Event)
    assert event.name == event_name

    # DB에서 직접 조회
    db_event = db_session.query(Event).filter_by(name=event_name).first()
    assert db_event is not None
    assert db_event.id == event.id
    assert db_event.name == event_name

def test_get_events_returns_all_events(db_session: Session):
    """
    EventRepository.get_events는 DB에 저장된 모든 이벤트를 반환해야 한다.
    """
    # Given: 여러 개의 이벤트를 DB에 저장
    repo = EventRepository()
    names = ["2025년 7월 회식", "2025년 8월 회식"]
    for name in names:
        repo.create_event(db_session, name)

    # When: get_events 호출
    events = repo.get_events(db_session)

    # Then: 모든 이벤트가 반환되어야 한다
    assert len(events) == 2
    returned_names = [e.name for e in events]
    for name in names:
        assert name in returned_names

def test_get_events_empty(db_session: Session):
    """
    EventRepository.get_events는 이벤트가 없을 때 빈 리스트를 반환해야 한다.
    """
    # Given: DB에 이벤트 없음

    # When: get_events 호출
    repo = EventRepository()
    events = repo.get_events(db_session)

    # Then: 빈 리스트 반환
    assert events == []