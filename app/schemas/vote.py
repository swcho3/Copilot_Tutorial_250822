from pydantic import BaseModel, Field

class VoteCreate(BaseModel):
    menu_id: int = Field(..., description="메뉴의 ID")

class Vote(BaseModel):
    vote_id: int
    event_id: int
    menu_id: int

    class Config:
        orm_mode = True

class VoteResult(BaseModel):
    menu_id: int
    name: str
    votes: int
