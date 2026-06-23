"""Pydantic request and response models for all endpoints."""

from typing import List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# /summarize
# ---------------------------------------------------------------------------


class SummarizeRequest(BaseModel):
    """Input payload for the /summarize endpoint."""

    text: str = Field(
        ...,
        min_length=10,
        description="The text to summarize. Must be at least 10 characters.",
        examples=["Artificial intelligence is transforming every industry by automating complex tasks."],
    )
    max_words: int = Field(
        default=100,
        ge=10,
        le=500,
        description="Maximum number of words in the summary (10–500).",
        examples=[100],
    )


class SummarizeResponse(BaseModel):
    """Response returned by the /summarize endpoint."""

    summary: str = Field(
        ...,
        description="The generated summary text.",
        examples=["AI is transforming industries by automating complex tasks."],
    )


# ---------------------------------------------------------------------------
# /translate
# ---------------------------------------------------------------------------


class TranslateRequest(BaseModel):
    """Input payload for the /translate endpoint."""

    text: str = Field(
        ...,
        min_length=1,
        description="The text to translate.",
        examples=["Hello, how are you?"],
    )
    target_language: str = Field(
        ...,
        min_length=2,
        description="The language to translate into (e.g. 'Spanish', 'French', 'Hindi').",
        examples=["Spanish"],
    )


class TranslateResponse(BaseModel):
    """Response returned by the /translate endpoint."""

    translated_text: str = Field(
        ...,
        description="The translated text.",
        examples=["Hola, ¿cómo estás?"],
    )
    target_language: str = Field(
        ...,
        description="The language the text was translated into.",
        examples=["Spanish"],
    )


# ---------------------------------------------------------------------------
# /generate-email
# ---------------------------------------------------------------------------


class GenerateEmailRequest(BaseModel):
    """Input payload for the /generate-email endpoint."""

    purpose: str = Field(
        ...,
        min_length=5,
        description="The purpose or goal of the email (e.g. 'apply for a software internship').",
        examples=["apply for a software engineering internship at Google"],
    )
    tone: str = Field(
        default="professional",
        description="Desired tone of the email (e.g. 'professional', 'friendly', 'formal').",
        examples=["professional"],
    )
    recipient: Optional[str] = Field(
        default=None,
        description="Name or role of the recipient (optional).",
        examples=["Hiring Manager"],
    )
    key_points: Optional[List[str]] = Field(
        default=None,
        description="Key points or details to include in the email body.",
        examples=[["3 years Python experience", "worked on open-source projects"]],
    )


class GenerateEmailResponse(BaseModel):
    """Response returned by the /generate-email endpoint."""

    subject: str = Field(
        ...,
        description="Generated email subject line.",
        examples=["Application for Software Engineering Internship"],
    )
    body: str = Field(
        ...,
        description="Generated email body.",
        examples=["Dear Hiring Manager,\n\nI am writing to express my interest in..."],
    )


# ---------------------------------------------------------------------------
# /health
# ---------------------------------------------------------------------------


class HealthResponse(BaseModel):
    """Response returned by the GET /health endpoint."""

    status: str = Field(default="ok", examples=["ok"])


# ---------------------------------------------------------------------------
# Error response
# ---------------------------------------------------------------------------


class ErrorResponse(BaseModel):
    """Standard error shape returned by global exception handlers."""

    error: str = Field(..., description="Short error category.", examples=["LLM provider error"])
    detail: str = Field(..., description="Human-readable error detail.", examples=["The upstream LLM service returned a 429 error."])
