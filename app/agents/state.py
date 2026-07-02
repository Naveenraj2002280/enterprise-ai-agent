"""LangGraph agent state definition."""

from typing import TypedDict, Annotated
import operator


class AgentState(TypedDict):
    """Shared state passed between LangGraph nodes.

    Attributes:
        query: The current user question.
        chat_history: Accumulated list of (role, content) tuples.
        retrieved_chunks: Raw chunks returned by the retriever.
        reranked_chunks: Chunks after cross-encoder reranking.
        context: Formatted context string built from reranked chunks.
        response: Final assistant response string.
        document_ids: Optional list of document IDs to scope retrieval.
        error: Error message, if any node failed.
        metadata: Arbitrary extra metadata passed through the graph.
    """

    query: str
    chat_history: Annotated[list[tuple[str, str]], operator.add]
    retrieved_chunks: list[dict]
    reranked_chunks: list[dict]
    context: str
    response: str
    document_ids: list[str]
    error: str | None
    metadata: dict
