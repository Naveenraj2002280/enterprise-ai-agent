"""LangGraph agent graph definition and compilation."""

from functools import lru_cache

from langgraph.graph import END, StateGraph

from app.agents.nodes import (
    build_context_node,
    condense_question_node,
    generate_response_node,
    rerank_node,
    retrieve_node,
)
from app.agents.state import AgentState
from app.core.logging import get_logger

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def build_agent_graph():
    """Build and compile the LangGraph RAG agent.

    Graph topology:
        condense_question
            → retrieve
            → rerank
            → build_context
            → generate_response
            → END

    Returns:
        Compiled LangGraph runnable.
    """
    graph = StateGraph(AgentState)

    # Register nodes
    graph.add_node("condense_question", condense_question_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("rerank", rerank_node)
    graph.add_node("build_context", build_context_node)
    graph.add_node("generate_response", generate_response_node)

    # Linear edges
    graph.set_entry_point("condense_question")
    graph.add_edge("condense_question", "retrieve")
    graph.add_edge("retrieve", "rerank")
    graph.add_edge("rerank", "build_context")
    graph.add_edge("build_context", "generate_response")
    graph.add_edge("generate_response", END)

    compiled = graph.compile()
    logger.info("Agent graph compiled")
    return compiled


async def run_agent(
    query: str,
    chat_history: list[tuple[str, str]] | None = None,
    document_ids: list[str] | None = None,
) -> dict:
    """Run the agent graph for a single turn.

    Args:
        query: The user's question.
        chat_history: Previous (role, content) pairs for context.
        document_ids: Optional list of document IDs to scope retrieval.

    Returns:
        Final AgentState dict containing 'response', 'reranked_chunks', etc.
    """
    initial_state: AgentState = {
        "query": query,
        "chat_history": chat_history or [],
        "retrieved_chunks": [],
        "reranked_chunks": [],
        "context": "",
        "response": "",
        "document_ids": document_ids or [],
        "error": None,
        "metadata": {},
    }

    agent = build_agent_graph()
    result = await agent.ainvoke(initial_state)
    return result
