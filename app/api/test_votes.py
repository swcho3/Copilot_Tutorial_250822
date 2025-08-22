from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
import pytest
from app.main import app
from app.models.event import Event
from app.models.menu import Menu

client = TestClient(app)

def test_create_vote(db_session: Session, event: Event, menu: Menu):
    """투표 생성 API가 정상적으로 작동해야 합니다."""
    # Given
    url = f"/api/events/{event.event_id}/votes"
    payload = {"menu_id": menu.id}

    # When
    response = client.post(url, json=payload)

    # Then
    assert response.status_code == 201
    data = response.json()
    assert data["event_id"] == event.event_id
    assert data["menu_id"] == menu.id

def test_create_vote_invalid_event(db_session: Session, menu: Menu):
    """존재하지 않는 이벤트에 대한 투표 시도는 실패해야 합니다."""
    # Given
    invalid_event_id = 999
    url = f"/api/events/{invalid_event_id}/votes"
    payload = {"menu_id": menu.id}

    # When
    response = client.post(url, json=payload)

    # Then
    assert response.status_code == 404
    assert "Event not found" in response.json()["detail"]

def test_create_vote_invalid_menu(db_session: Session, event: Event):
    """존재하지 않는 메뉴에 대한 투표 시도는 실패해야 합니다."""
    # Given
    invalid_menu_id = 999
    url = f"/api/events/{event.event_id}/votes"
    payload = {"menu_id": invalid_menu_id}

    # When
    response = client.post(url, json=payload)

    # Then
    assert response.status_code == 404
    assert "Menu not found" in response.json()["detail"]

def test_get_vote_results_empty(db_session: Session, event: Event, menu: Menu):
    """투표가 없는 경우 모든 메뉴의 투표 수가 0으로 반환되어야 합니다."""
    # Given
    url = f"/api/events/{event.event_id}/results"

    # When
    response = client.get(url)

    # Then
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["menu_id"] == menu.id
    assert data[0]["votes"] == 0

def test_get_vote_results_with_votes(db_session: Session, event: Event):
    """투표 수가 많은 순서대로 결과가 정렬되어 반환되어야 합니다."""
    # Given: 메뉴와 투표 데이터 생성
    menu1 = Menu(name="삼겹살", event_id=event.event_id)
    menu2 = Menu(name="치킨", event_id=event.event_id)
    db_session.add_all([menu1, menu2])
    db_session.commit()

    # 삼겹살에 2표, 치킨에 1표 투표
    url = f"/api/events/{event.event_id}/votes"
    client.post(url, json={"menu_id": menu1.id})
    client.post(url, json={"menu_id": menu1.id})
    client.post(url, json={"menu_id": menu2.id})

    # When: 결과 조회
    results_url = f"/api/events/{event.event_id}/results"
    response = client.get(results_url)

    # Then: 투표 수 내림차순으로 정렬되어 있어야 함
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["menu_id"] == menu1.id
    assert data[0]["votes"] == 2
    assert data[1]["menu_id"] == menu2.id
    assert data[1]["votes"] == 1
