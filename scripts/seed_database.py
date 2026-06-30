"""Seed the database with a default admin user.

Usage:
    python -m scripts.seed_database
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.postgres import create_tables
from app.db.session import AsyncSessionLocal
from app.services.auth_service import register_user
from app.utils.exceptions import ConflictException


async def seed() -> None:
    print("Creating tables...")
    await create_tables()

    async with AsyncSessionLocal() as db:
        try:
            user = await register_user(
                db,
                username="admin",
                email="admin@example.com",
                password="Admin1234!",
                full_name="System Administrator",
            )
            await db.commit()
            print(f"Admin user created: {user.username} (id={user.id})")
        except ConflictException:
            print("Admin user already exists — skipping")
        except Exception as exc:
            await db.rollback()
            print(f"Error: {exc}")
            raise


if __name__ == "__main__":
    asyncio.run(seed())
