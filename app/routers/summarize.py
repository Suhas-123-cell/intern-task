"""Router for the POST /summarize endpoint."""

import logging

from fastapi import APIRouter

from app.schemas import SummarizeRequest, SummarizeResponse
from app.services.llm import complete

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/summarize",
    response_model=SummarizeResponse,
    summary="Summarize text",
    description=(
        "Accepts a block of text and returns a concise summary. "
        "Optionally specify `max_words` to control the length of the output."
    ),
    tags=["NLP"],
)
def summarize(payload: SummarizeRequest) -> SummarizeResponse:
    """
    Generate a summary of the provided text.

    Args:
        payload: Validated request body containing `text` and optional `max_words`.

    Returns:
        SummarizeResponse with the generated summary string.
    """
    logger.info("POST /summarize | text_chars=%d | max_words=%d", len(payload.text), payload.max_words)

    prompt = (
        f"Summarize the following text in no more than {payload.max_words} words. "
        "Return only the summary, with no preamble or commentary.\n\n"
        f"TEXT:\n{payload.text}"
    )

    summary = complete(prompt)
    return SummarizeResponse(summary=summary)
