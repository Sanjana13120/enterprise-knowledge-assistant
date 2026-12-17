from fastapi import FastAPI

from app.core.config import settings

app = FastAPI(title= settings.APP_NAME , description= "AI-powered enterprise knowledge retrieval system", version="1.0.0", debug=settings.DEBUG)

@app.get("/health")
async def get_health():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "environment": settings.APP_ENV,
    }
