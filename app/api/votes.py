from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.vote import VoteCreate, Vote, VoteResult
from app.repository.vote_repository import VoteRepository

router = APIRouter()
vote_repository = VoteRepository()

@router.post("/api/events/{event_id}/votes", response_model=Vote, status_code=201)
def create_vote(event_id: int, vote: VoteCreate, db: Session = Depends(get_db)):
    """
    특정 이벤트의 메뉴에 투표합니다.
    """
    return vote_repository.create_vote(db, event_id, vote.menu_id)

@router.get("/api/events/{event_id}/results", response_model=list[VoteResult])
def get_vote_results(event_id: int, db: Session = Depends(get_db)):
    """
    특정 이벤트의 메뉴별 투표 수를 조회합니다.
    """
    return vote_repository.get_vote_results(db, event_id)
