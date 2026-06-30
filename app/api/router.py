"""Central API router — includes all route modules."""

from fastapi import APIRouter

from app.api.routes.auth import router as auth_router
from app.api.routes.chat import router as chat_router
from app.api.routes.documents import router as documents_router
from app.api.routes.health import router as health_router
from app.api.routes.upload import router as upload_router

api_router = APIRouter()

# Health (no prefix — available at /api/v1/health)
api_router.include_router(health_router)

# Auth
api_router.include_router(auth_router)

# Document management
api_router.include_router(documents_router)

# File upload
api_router.include_router(upload_router)

# Chat
api_router.include_router(chat_router)
