"""Bulk-load documents from a directory into the RAG pipeline.

Usage:
    python -m scripts.load_documents --dir /path/to/docs --user-id <uuid>
"""

import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.postgres import create_tables
from app.db.session import AsyncSessionLocal
from app.services.document_service import upload_document


async def load_directory(docs_dir: str, user_id: str) -> None:
    await create_tables()

    directory = Path(docs_dir)
    if not directory.is_dir():
        print(f"Directory not found: {docs_dir}")
        sys.exit(1)

    supported = {".pdf", ".docx", ".txt", ".md"}
    files = [f for f in directory.iterdir() if f.suffix.lower() in supported]

    print(f"Found {len(files)} files in {docs_dir}")

    async with AsyncSessionLocal() as db:
        for file_path in files:
            try:
                print(f"  Loading: {file_path.name} ...", end="", flush=True)
                data = file_path.read_bytes()
                doc = await upload_document(db, data, file_path.name, user_id)
                await db.commit()
                print(f" ✓ ({doc.chunk_count} chunks, status={doc.status})")
            except Exception as exc:
                await db.rollback()
                print(f" ✗ Error: {exc}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Bulk-load documents into the RAG pipeline")
    parser.add_argument("--dir", required=True, help="Path to directory containing documents")
    parser.add_argument("--user-id", required=True, help="UUID of the owner user")
    args = parser.parse_args()

    asyncio.run(load_directory(args.dir, args.user_id))
