"""Router for the POST /generate-email endpoint."""

import logging

from fastapi import APIRouter

from app.schemas import GenerateEmailRequest, GenerateEmailResponse
from app.services.llm import complete

logger = logging.getLogger(__name__)

router = APIRouter()


def _build_email_prompt(payload: GenerateEmailRequest) -> str:
    """Construct the LLM prompt from the email generation request."""
    parts = [
        f"Write a {payload.tone} email for the following purpose: {payload.purpose}.",
    ]

    if payload.recipient:
        parts.append(f"The email is addressed to: {payload.recipient}.")

    if payload.key_points:
        bullet_points = "\n".join(f"- {point}" for point in payload.key_points)
        parts.append(f"Include these key points:\n{bullet_points}")

    parts.append(
        "Return your response in EXACTLY this format with no other text:\n"
        "SUBJECT: <subject line here>\n"
        "BODY:\n<email body here>"
    )

    return "\n\n".join(parts)


def _parse_email_response(raw: str) -> tuple[str, str]:
    """
    Extract subject and body from the raw LLM output.

    Falls back gracefully if the model doesn't follow the format exactly.
    """
    subject = ""
    body = raw

    for line in raw.splitlines():
        if line.upper().startswith("SUBJECT:"):
            subject = line[len("SUBJECT:"):].strip()
            break

    if "BODY:" in raw.upper():
        body_start = raw.upper().index("BODY:") + len("BODY:")
        body = raw[body_start:].strip()

    return subject or "No subject", body


@router.post(
    "/generate-email",
    response_model=GenerateEmailResponse,
    summary="Generate an email",
    description=(
        "Generates a complete email (subject + body) based on the provided purpose, "
        "tone, optional recipient, and optional key points to include."
    ),
    tags=["Email"],
)
def generate_email(payload: GenerateEmailRequest) -> GenerateEmailResponse:
    """
    Generate a complete email from the provided parameters.

    Args:
        payload: Validated request body with purpose, tone, recipient, and key_points.

    Returns:
        GenerateEmailResponse with a subject line and body text.
    """
    logger.info(
        "POST /generate-email | purpose_chars=%d | tone=%s | recipient=%s",
        len(payload.purpose),
        payload.tone,
        payload.recipient or "N/A",
    )

    prompt = _build_email_prompt(payload)
    raw_output = complete(prompt)

    subject, body = _parse_email_response(raw_output)
    return GenerateEmailResponse(subject=subject, body=body)
