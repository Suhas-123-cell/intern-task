"""Router for the POST /translate endpoint."""

import logging

from fastapi import APIRouter

from app.schemas import TranslateRequest, TranslateResponse
from app.services.llm import complete

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/translate",
    response_model=TranslateResponse,
    summary="Translate text",
    description=(
        "Translates the given text into the specified target language. "
        "Supports any language the underlying model knows."
    ),
    tags=["NLP"],
)
def translate(payload: TranslateRequest) -> TranslateResponse:
    """
    Translate text into the target language.

    Args:
        payload: Validated request body with `text` and `target_language`.

    Returns:
        TranslateResponse containing the translated text and target language.
    """
    logger.info(
        "POST /translate | text_chars=%d | target_language=%s",
        len(payload.text),
        payload.target_language,
    )

    prompt = (
        f"Translate the following text into {payload.target_language}. "
        "Return only the translated text, with no preamble or explanation.\n\n"
        f"TEXT:\n{payload.text}"
    )

    translated = complete(prompt)
    return TranslateResponse(translated_text=translated, target_language=payload.target_language)
