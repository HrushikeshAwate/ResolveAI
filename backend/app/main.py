from fastapi import FastAPI

app = FastAPI(
    title="ResolveAI API",
    description="Backend API for the ResolveAI AI workspace",
    version="0.1.0",
)

@app.get("/health")
def health_check():
    return {"status": "ok"}


