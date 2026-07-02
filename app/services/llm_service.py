"""Service layer for direct LLM calls (outside the agent graph)."""

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.logging import get_logger
from app.llm.factory import get_chat_model
from app.utils.exceptions import LLMException

logger = get_logger(__name__)


async def simple_completion(
    prompt: str,
    system_message: str | None = None,
    temperature: float = 0.2,
) -> str:
    """Run a simple single-turn completion.

    Args:
        prompt: User prompt text.
        system_message: Optional system instruction.
        temperature: Sampling temperature.

    Returns:
        The model's text response.

    Raises:
        LLMException: On any LLM call failure.
    """
    try:
        llm = get_chat_model(temperature=temperature)
        messages = []
        if system_message:
            messages.append(SystemMessage(content=system_message))
        messages.append(HumanMessage(content=prompt))

        result = await llm.ainvoke(messages)
        return result.content.strip()
    except Exception as exc:
        logger.error("LLM completion failed", error=str(exc))
        raise LLMException(str(exc)) from exc
