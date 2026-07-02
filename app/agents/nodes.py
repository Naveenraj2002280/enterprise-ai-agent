"""LangGraph node functions for the enterprise RAG agent."""

from langchain_core.messages import AIMessage, HumanMessage

from app.agents.prompts import condense_prompt, rag_prompt, general_prompt
from app.agents.state import AgentState
from app.core.logging import get_logger
from app.llm.factory import get_chat_model
from app.rag.retriever import retrieve
from app.rag.reranker import rerank

logger = get_logger(__name__)


def _history_to_messages(history: list[tuple[str, str]]):
    """Convert (role, content) tuples to LangChain message objects."""
    messages = []
    for role, content in history:
        if role == "user":
            messages.append(HumanMessage(content=content))
        else:
            messages.append(AIMessage(content=content))
    return messages


async def condense_question_node(state: AgentState) -> dict:
    """If there is chat history, condense the follow-up into a standalone question."""
    history = state.get("chat_history", [])
    query = state["query"]

    if not history:
        return {"query": query}

    try:
        llm = get_chat_model()
        chain = condense_prompt | llm
        result = await chain.ainvoke(
            {
                "chat_history": _history_to_messages(history),
                "query": query,
            }
        )
        condensed = result.content.strip()
        logger.debug("Condensed question", original=query, condensed=condensed)
        return {"query": condensed}
    except Exception as exc:
        logger.warning("Question condensing failed, using original", error=str(exc))
        return {"query": query}


async def retrieve_node(state: AgentState) -> dict:
    """Retrieve relevant document chunks from Qdrant."""
    try:
        chunks = await retrieve(
            query=state["query"],
            document_ids=state.get("document_ids") or None,
        )
        return {"retrieved_chunks": chunks}
    except Exception as exc:
        logger.error("Retrieval failed", error=str(exc))
        return {"retrieved_chunks": [], "error": str(exc)}


def rerank_node(state: AgentState) -> dict:
    """Re-rank retrieved chunks with a cross-encoder."""
    chunks = state.get("retrieved_chunks", [])
    reranked = rerank(query=state["query"], chunks=chunks)
    return {"reranked_chunks": reranked}


def build_context_node(state: AgentState) -> dict:
    """Format reranked chunks into a single context string."""
    chunks = state.get("reranked_chunks", [])
    if not chunks:
        return {"context": "No relevant documents found."}

    parts: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        payload = chunk.get("payload", {})
        filename = payload.get("filename", "unknown")
        text = payload.get("text", "")
        parts.append(f"[Source {i}: {filename}]\n{text}")

    context = "\n\n---\n\n".join(parts)
    return {"context": context}


async def generate_response_node(state: AgentState) -> dict:
    """Call the LLM with context + history and produce the final response."""
    context = state.get("context", "")
    history = state.get("chat_history", [])
    query = state["query"]

    try:
        llm = get_chat_model()

        if context and context != "No relevant documents found.":
            chain = rag_prompt | llm
            result = await chain.ainvoke(
                {
                    "context": context,
                    "chat_history": _history_to_messages(history),
                    "query": query,
                }
            )
        else:
            # Fallback to general assistant when no context is available
            chain = general_prompt | llm
            result = await chain.ainvoke(
                {
                    "chat_history": _history_to_messages(history),
                    "query": query,
                }
            )

        response = result.content.strip()
        logger.debug("Generated response", length=len(response))
        return {"response": response}

    except Exception as exc:
        logger.error("Response generation failed", error=str(exc))
        return {
            "response": "I'm sorry, I encountered an error generating a response. Please try again.",
            "error": str(exc),
        }
