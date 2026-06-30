"""Prompt templates for the enterprise AI agent."""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# ---------------------------------------------------------------------------
# RAG answer prompt
# ---------------------------------------------------------------------------

RAG_SYSTEM = """\
You are a knowledgeable enterprise assistant with access to internal documents.
Answer the user's question using ONLY the context provided below.
If the context does not contain enough information to answer confidently, say so clearly.
Do not make up facts. Cite the source document where relevant.

Context:
{context}
"""

rag_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", RAG_SYSTEM),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{query}"),
    ]
)

# ---------------------------------------------------------------------------
# Standalone question condenser
# Rewrites a follow-up question so it can be understood without prior context.
# ---------------------------------------------------------------------------

CONDENSE_SYSTEM = """\
Given the following conversation history and a follow-up question, rewrite the
follow-up question to be a self-contained, standalone question.
Do NOT answer it — only rewrite it.
"""

condense_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", CONDENSE_SYSTEM),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "Follow-up question: {query}\n\nStandalone question:"),
    ]
)

# ---------------------------------------------------------------------------
# General assistant (no RAG context)
# ---------------------------------------------------------------------------

GENERAL_SYSTEM = """\
You are a helpful enterprise AI assistant.
Answer questions clearly and concisely.
If you are unsure, acknowledge the uncertainty rather than guessing.
"""

general_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", GENERAL_SYSTEM),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{query}"),
    ]
)
