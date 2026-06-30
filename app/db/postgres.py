"""PostgreSQL table creation and health check helpers."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app.core.logging import get_logger
from app.db.session import Base, engine

logger = get_logger(__name__)


async def create_tables() -> None:
    """Create all ORM-mapped tables if they don't already exist."""
    # Import models so their metadata is registered before create_all
    import app.models.user  # noqa: F401
    import app.models.document  # noqa: F401
    import app.models.chat  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created / verified")


async def drop_tables() -> None:
    """Drop all tables — use only in tests or local dev reset."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    logger.warning("All database tables dropped")


async def check_postgres_health(db_engine: AsyncEngine | None = None) -> bool:
    """Return True if the database is reachable."""
    try:
        eng = db_engine or engine
        async with eng.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception as exc:
        logger.error("PostgreSQL health check failed", error=str(exc))
        return False
