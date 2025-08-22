from pydantic import BaseModel, constr

class MenuCreate(BaseModel):
    name: constr(min_length=1, strip_whitespace=True)  # type: ignore

class Menu(BaseModel):
    id: int
    event_id: int
    name: str

    class Config:
        orm_mode = True
