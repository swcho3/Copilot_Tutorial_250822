from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from app.models.vote import Vote
from app.models.event import Event
from app.models.menu import Menu
from app.schemas.vote import VoteResult
from typing import List, Any
from sqlalchemy.sql import func as sql_func

class VoteRepository:
    def create_vote(self, db: Session, event_id: int, menu_id: int) -> Vote:
        """투표를 생성합니다.

        Args:
            db (Session): DB 세션
            event_id (int): 이벤트 ID
            menu_id (int): 메뉴 ID

        Returns:
            Vote: 생성된 투표 객체

        Raises:
            HTTPException: 이벤트나 메뉴가 존재하지 않을 때, 또는 다른 이벤트의 메뉴에 투표할 때
        """
        # 이벤트 존재 여부 확인
        event = db.query(Event).filter_by(event_id=event_id).first()
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")

        # 메뉴가 존재하고 해당 이벤트에 속하는지 확인
        menu = db.query(Menu).filter_by(id=menu_id).first()
        if not menu:
            raise HTTPException(status_code=404, detail="Menu not found")
        if menu.event_id != event_id:
            raise HTTPException(
                status_code=400, 
                detail="Menu does not belong to this event"
            )

        try:
            vote = Vote(event_id=event_id, menu_id=menu_id)
            db.add(vote)
            db.commit()
            db.refresh(vote)
            return vote
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Invalid vote data")

    def get_vote_results(self, db: Session, event_id: int) -> List[VoteResult]:
        """특정 이벤트의 메뉴별 투표 결과를 반환합니다.

        Args:
            db (Session): DB 세션
            event_id (int): 이벤트 ID

        Returns:
            List[VoteResult]: 메뉴별 투표 수 목록 (투표 수 내림차순)

        Raises:
            HTTPException: 이벤트가 존재하지 않을 때
        """
        # 이벤트 존재 여부 확인
        event = db.query(Event).filter_by(event_id=event_id).first()
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")

        # 메뉴별 투표 수 집계 쿼리
        results = (
            db.query(
                Menu.id.label("menu_id"),  # type: ignore
                Menu.name.label("name"),  # type: ignore
                sql_func.count(Vote.vote_id).label("votes")  # type: ignore
            )
            .select_from(Menu)  # type: ignore
            .outerjoin(Vote)  # type: ignore
            .filter(Menu.event_id == event_id)  # type: ignore
            .group_by(Menu.id, Menu.name)  # type: ignore
            .order_by(sql_func.count(Vote.vote_id).desc())  # type: ignore
            .all()
        )

        # Convert query results to VoteResult objects
        return [
            VoteResult(
                menu_id=int(r.menu_id),  # type: ignore
                name=str(r.name),  # type: ignore
                votes=int(r.votes)  # type: ignore
            )
            for r in results
        ]
