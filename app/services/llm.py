"""
LLM service wrapper.

All endpoints call `complete()` from this module. To swap providers,
change only this file — the rest of the codebase stays the same.
"""

import logging

from openai import OpenAI, APIConnectionError, APIStatusError, RateLimitError

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Raised when the LLM provider returns an error or is unreachable."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.status_code = status_code


# Reuse a single client instance for the lifetime of the process.
_client = OpenAI(
    api_key=settings.groq_api_key,
    base_url=settings.groq_base_url,
)


def complete(prompt: str) -> str:
    """
    Send *prompt* to the configured LLM and return the text response.

    Args:
        prompt: The full prompt string to send.

    Returns:
        The model's text response as a plain string.

    Raises:
        LLMError: On any provider-side failure (connection, rate limit, API error).
    """
    logger.info("Calling LLM | model=%s | prompt_chars=%d", settings.llm_model, len(prompt))

    try:
        response = _client.chat.completions.create(
            model=settings.llm_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
    except RateLimitError as exc:
        logger.error("LLM rate limit exceeded: %s", exc)
        raise LLMError("LLM provider rate limit exceeded. Try again later.", status_code=429) from exc
    except APIConnectionError as exc:
        logger.error("LLM connection error: %s", exc)
        raise LLMError("Could not reach the LLM provider. Check network and API base URL.", status_code=503) from exc
    except APIStatusError as exc:
        logger.error("LLM API error %s: %s", exc.status_code, exc.message)
        raise LLMError(f"LLM provider returned an error: {exc.message}", status_code=502) from exc

    text = response.choices[0].message.content or ""
    logger.info("LLM response received | chars=%d", len(text))
    return text.strip()
