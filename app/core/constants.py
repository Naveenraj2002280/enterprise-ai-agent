"""Application-wide constants."""

# API versions
API_V1 = "/api/v1"

# Token types
TOKEN_TYPE_BEARER = "bearer"

# Document status
class DocumentStatus:
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


# Chat roles
class ChatRole:
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


# LLM providers
class LLMProvider:
    OPENAI = "openai"
    OLLAMA = "ollama"


# Embedding providers
class EmbeddingProvider:
    OPENAI = "openai"
    LOCAL = "local"


# Supported MIME types
SUPPORTED_MIME_TYPES: dict[str, str] = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "txt": "text/plain",
    "md": "text/markdown",
}

# Vector dimension per embedding model
EMBEDDING_DIMENSIONS: dict[str, int] = {
    "text-embedding-3-small": 1536,
    "text-embedding-3-large": 3072,
    "text-embedding-ada-002": 1536,
    "all-MiniLM-L6-v2": 384,
}

# Default system prompt placeholder key
SYSTEM_PROMPT_KEY = "system"

# Pagination defaults
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
