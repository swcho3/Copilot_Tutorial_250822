import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models.vote import Vote
from app.models.event import Event
from app.models.menu import Menu
from app.repository.vote_repository import VoteRepository
from fastapi import HTTPException

@pytest.fixture(scope="function")
def db_session():
    """테스트용 DB 세션을 제공합니다."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Event.__table__.create(bind=engine)
    Menu.__table__.create(bind=engine)
    Vote.__table__.create(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def event(db_session: Session) -> Event:
    """테스트용 이벤트를 생성합니다."""
    event = Event(name="2025년 7월 회식")
    db_session.add(event)
    db_session.commit()
    return event

@pytest.fixture
def menu(db_session: Session, event: Event) -> Menu:
    """테스트용 메뉴를 생성합니다."""
    menu = Menu(name="삼겹살", event_id=event.event_id)
    db_session.add(menu)
    db_session.commit()
    return menu

def test_create_vote(db_session: Session, event: Event, menu: Menu):
    """투표 생성이 정상적으로 동작해야 합니다."""
    # Given
    repo = VoteRepository()

    # When
    vote = repo.create_vote(db_session, event.event_id, menu.id)

    # Then
    assert vote.event_id == event.event_id
    assert vote.menu_id == menu.id

    # DB에서 직접 조회
    db_vote = db_session.query(Vote).first()
    assert db_vote is not None
    assert db_vote.event_id == event.event_id
    assert db_vote.menu_id == menu.id

def test_create_vote_invalid_event(db_session: Session, menu: Menu):
    """존재하지 않는 이벤트에 대한 투표는 실패해야 합니다."""
    # Given
    repo = VoteRepository()
    invalid_event_id = 999

    # When/Then
    with pytest.raises(HTTPException) as exc_info:
        repo.create_vote(db_session, invalid_event_id, menu.id)
    assert exc_info.value.status_code == 404
    assert "Event not found" in exc_info.value.detail

def test_create_vote_invalid_menu(db_session: Session, event: Event):
    """존재하지 않는 메뉴에 대한 투표는 실패해야 합니다."""
    # Given
    repo = VoteRepository()
    invalid_menu_id = 999

    # When/Then
    with pytest.raises(HTTPException) as exc_info:
        repo.create_vote(db_session, event.event_id, invalid_menu_id)
    assert exc_info.value.status_code == 404
    assert "Menu not found" in exc_info.value.detail

def test_create_vote_menu_from_different_event(db_session: Session, menu: Menu):
    """다른 이벤트의 메뉴에 대한 투표는 실패해야 합니다."""
    # Given
    repo = VoteRepository()
    other_event = Event(name="2025년 8월 회식")
    db_session.add(other_event)
    db_session.commit()

    # When/Then
    with pytest.raises(HTTPException) as exc_info:
        repo.create_vote(db_session, other_event.event_id, menu.id)
    assert exc_info.value.status_code == 400
    assert "does not belong to this event" in exc_info.value.detail

def test_get_vote_results_no_votes(db_session: Session, event: Event, menu: Menu):
    """투표가 없는 경우 모든 메뉴의 투표 수가 0이어야 합니다."""
    # Given
    repo = VoteRepository()

    # When
    results = repo.get_vote_results(db_session, event.event_id)

    # Then
    assert len(results) == 1
    assert results[0].menu_id == menu.id
    assert results[0].name == menu.name
    assert results[0].votes == 0

def test_get_vote_results_with_votes(db_session: Session, event: Event):
    """투표 수가 많은 순서대로 결과가 정렬되어야 합니다."""
    # Given
    repo = VoteRepository()
    
    # 메뉴 생성
    menu1 = Menu(name="삼겹살", event_id=event.event_id)
    menu2 = Menu(name="치킨", event_id=event.event_id)
    db_session.add_all([menu1, menu2])
    db_session.commit()

    # 투표 생성
    votes = [
        Vote(event_id=event.event_id, menu_id=menu1.id),  # 삼겹살 2표
        Vote(event_id=event.event_id, menu_id=menu1.id),
        Vote(event_id=event.event_id, menu_id=menu2.id),  # 치킨 1표
    ]
    db_session.add_all(votes)
    db_session.commit()

    # When
    results = repo.get_vote_results(db_session, event.event_id)

    # Then
    assert len(results) == 2
    assert results[0].menu_id == menu1.id  # 첫 번째가 삼겹살
    assert results[0].votes == 2
    assert results[1].menu_id == menu2.id  # 두 번째가 치킨
    assert results[1].votes == 1

def test_get_vote_results_invalid_event(db_session: Session):
    """존재하지 않는 이벤트의 투표 결과 조회는 실패해야 합니다."""
    # Given
    repo = VoteRepository()
    invalid_event_id = 999

    # When/Then
    with pytest.raises(HTTPException) as exc_info:
        repo.get_vote_results(db_session, invalid_event_id)
    assert exc_info.value.status_code == 404
    assert "Event not found" in exc_info.value.detail
