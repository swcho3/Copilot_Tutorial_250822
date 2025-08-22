from fastapi import FastAPI
from app.api import events, menus, votes
from app.models import event, menu, vote
from app.database import engine
from fastapi.middleware.cors import CORSMiddleware

# Create database tables
event.Base.metadata.create_all(bind=engine)
menu.Base.metadata.create_all(bind=engine)
vote.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="회식 메뉴 투표 API",
    description="회식 이벤트별 메뉴 투표를 관리하는 API",
    version="1.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(events.router, tags=["events"])
app.include_router(menus.router, tags=["menus"])
app.include_router(votes.router, tags=["votes"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
    uvicorn.run(app, host="0.0.0.0", port=8000)
