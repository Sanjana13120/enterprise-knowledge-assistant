from fastapi import FastAPI

from app.core.config import settings
from app.api.documents import router as documents_router
from app.api.query import router as query_router

app = FastAPI(title= settings.APP_NAME , description= "AI-powered enterprise knowledge retrieval system", version="1.0.0", debug=settings.DEBUG)

app.include_router(documents_router)
app.include_router(query_router)

@app.get("/health")
async def get_health():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "environment": settings.APP_ENV,
    }
