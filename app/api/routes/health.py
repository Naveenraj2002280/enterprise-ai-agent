"""Health-check endpoint."""

from fastapi import APIRouter

from app.core.config import settings
from app.db.postgres import check_postgres_health
from app.db.qdrant import check_qdrant_health
from app.schemas.response import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, summary="Service health check")
async def health_check() -> HealthResponse:
    """Return the health status of all dependent services."""
    pg_ok = await check_postgres_health()
    qdrant_ok = await check_qdrant_health()

    all_ok = pg_ok and qdrant_ok
    status = "healthy" if all_ok else ("degraded" if pg_ok or qdrant_ok else "unhealthy")

    return HealthResponse(
        status=status,
        version="1.0.0",
        services={
            "postgres": pg_ok,
            "qdrant": qdrant_ok,
        },
    )
