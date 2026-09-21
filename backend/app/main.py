from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.documents import router as documents_router


app = FastAPI(
    title="ResolveAI API",
    description="Backend API for the ResolveAI AI workspace",
    version="0.1.0",
)


app.include_router(auth_router)
app.include_router(documents_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}