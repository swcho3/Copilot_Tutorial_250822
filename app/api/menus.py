from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.menu import MenuCreate, Menu
from app.repository.menu_repository import MenuRepository

router = APIRouter()
menu_repository = MenuRepository()

@router.post("/api/events/{event_id}/menus", response_model=Menu, status_code=201)
def create_menu(event_id: int, menu: MenuCreate, db: Session = Depends(get_db)):
    """
    특정 회식 이벤트에 메뉴 후보를 제안합니다.
    """
    return menu_repository.create_menu(db, event_id, menu.name)

@router.get("/api/events/{event_id}/menus", response_model=list[Menu])
def list_menus(event_id: int, db: Session = Depends(get_db)):
    """
    특정 이벤트에 제안된 모든 메뉴 후보를 조회합니다.
    """
    return menu_repository.get_menus(db, event_id)
