import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models.menu import Menu
from app.models.event import Event
from app.repository.menu_repository import MenuRepository
from fastapi import HTTPException

# SQLite 메모리 DB로 테스트
@pytest.fixture(scope="function")
def db_session():
    """
    각 테스트마다 새로운 메모리 DB 세션을 제공합니다.
    """
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Event.__table__.create(bind=engine)
    Menu.__table__.create(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture(scope="function")
def event(db_session: Session) -> Event:
    """테스트용 이벤트를 생성합니다."""
    event = Event(name="2025년 7월 회식")
    db_session.add(event)
    db_session.commit()
    return event

def test_create_menu(db_session: Session, event: Event):
    """
    MenuRepository.create_menu는 새로운 Menu를 DB에 저장하고 반환해야 한다.
    """
    # Given: MenuRepository 인스턴스와 메뉴 이름
    repo = MenuRepository()
    menu_name = "삼겹살"

    # When: create_menu를 호출
    menu = repo.create_menu(db_session, event.event_id, menu_name)

    # Then: 반환값이 Menu 인스턴스이고, DB에 저장되어 있어야 한다
    assert isinstance(menu, Menu)
    assert menu.name == menu_name
    assert menu.event_id == event.event_id

    # DB에서 직접 조회
    db_menu = db_session.query(Menu).filter_by(name=menu_name).first()
    assert db_menu is not None
    assert db_menu.id == menu.id
    assert db_menu.name == menu_name

def test_create_menu_duplicate_name(db_session: Session, event: Event):
    """
    동일한 이벤트에 같은 이름의 메뉴를 중복 생성할 수 없다.
    """
    # Given: 이미 존재하는 메뉴
    repo = MenuRepository()
    menu_name = "삼겹살"
    repo.create_menu(db_session, event.event_id, menu_name)

    # When/Then: 같은 이름으로 다시 생성 시도하면 예외 발생
    with pytest.raises(HTTPException) as exc_info:
        repo.create_menu(db_session, event.event_id, menu_name)
    assert exc_info.value.status_code == 400
    assert "already exists" in str(exc_info.value.detail)

def test_create_menu_invalid_event(db_session: Session):
    """
    존재하지 않는 이벤트에 메뉴를 생성할 수 없다.
    """
    # Given: 존재하지 않는 이벤트 ID
    repo = MenuRepository()
    invalid_event_id = 999

    # When/Then: 메뉴 생성 시도시 예외 발생
    with pytest.raises(HTTPException) as exc_info:
        repo.create_menu(db_session, invalid_event_id, "삼겹살")
    assert exc_info.value.status_code == 404
    assert "not found" in str(exc_info.value.detail)

def test_get_menus_returns_all_menus(db_session: Session, event: Event):
    """
    MenuRepository.get_menus는 특정 이벤트의 모든 메뉴를 반환해야 한다.
    """
    # Given: 여러 개의 메뉴를 DB에 저장
    repo = MenuRepository()
    menu_names = ["삼겹살", "치킨"]
    for name in menu_names:
        repo.create_menu(db_session, event.event_id, name)

    # When: get_menus 호출
    menus = repo.get_menus(db_session, event.event_id)

    # Then: 모든 메뉴가 반환되어야 한다
    assert len(menus) == 2
    returned_names = [m.name for m in menus]
    for name in menu_names:
        assert name in returned_names

def test_get_menus_empty(db_session: Session, event: Event):
    """
    MenuRepository.get_menus는 메뉴가 없을 때 빈 리스트를 반환해야 한다.
    """
    # Given: DB에 메뉴 없음

    # When: get_menus 호출
    repo = MenuRepository()
    menus = repo.get_menus(db_session, event.event_id)

    # Then: 빈 리스트 반환
    assert menus == []

def test_get_menus_invalid_event(db_session: Session):
    """
    존재하지 않는 이벤트의 메뉴를 조회할 수 없다.
    """
    # Given: 존재하지 않는 이벤트 ID
    repo = MenuRepository()
    invalid_event_id = 999

    # When/Then: 메뉴 조회 시도시 예외 발생
    with pytest.raises(HTTPException) as exc_info:
        repo.get_menus(db_session, invalid_event_id)
    assert exc_info.value.status_code == 404
    assert "not found" in str(exc_info.value.detail)
