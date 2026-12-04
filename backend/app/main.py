from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
import app.models  # Register all SQLAlchemy models before local table creation.

from app.api.auth import router as auth_router
from app.api.documents import router as documents_router
from app.api import conversations
from app.api.messages import router as messages_router

app = FastAPI(
    title="ResolveAI API",
    description="Backend API for the ResolveAI AI workspace",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if settings.demo_mode:
    Base.metadata.create_all(bind=engine)
    if "document_ids" not in {column["name"] for column in inspect(engine).get_columns("conversations")}:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE conversations ADD COLUMN document_ids JSON NOT NULL DEFAULT '[]'"))

app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(conversations.router)
app.include_router(messages_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
