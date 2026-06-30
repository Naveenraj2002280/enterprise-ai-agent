"""Document text extraction and chunking utilities."""

import io
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document as LCDocument

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def load_text_from_file(file_path: str | Path) -> str:
    """Extract raw text from a supported document type.

    Supports: .pdf, .docx, .txt, .md
    """
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".pdf":
        return _extract_pdf(path)
    if ext == ".docx":
        return _extract_docx(path)
    if ext in (".txt", ".md"):
        return path.read_text(encoding="utf-8", errors="replace")

    raise ValueError(f"Unsupported file type: {ext}")


def _extract_pdf(path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages)


def _extract_docx(path: Path) -> str:
    from docx import Document as DocxDocument

    doc = DocxDocument(str(path))
    return "\n".join(para.text for para in doc.paragraphs if para.text.strip())


def chunk_text(
    text: str,
    metadata: dict | None = None,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> list[LCDocument]:
    """Split *text* into overlapping chunks with optional metadata.

    Returns:
        List of LangChain Document objects, each carrying the supplied metadata
        and an added ``chunk_index`` field.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size or settings.chunk_size,
        chunk_overlap=chunk_overlap or settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    base_meta = metadata or {}
    raw_chunks = splitter.split_text(text)

    chunks: list[LCDocument] = []
    for idx, chunk in enumerate(raw_chunks):
        chunks.append(
            LCDocument(
                page_content=chunk,
                metadata={**base_meta, "chunk_index": idx},
            )
        )

    logger.debug("Chunked document", total_chunks=len(chunks), chunk_size=chunk_size or settings.chunk_size)
    return chunks


def load_and_chunk(
    file_path: str | Path,
    metadata: dict | None = None,
) -> list[LCDocument]:
    """Convenience: extract text from *file_path* then chunk it."""
    text = load_text_from_file(file_path)
    return chunk_text(text, metadata=metadata)
