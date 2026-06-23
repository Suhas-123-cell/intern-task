"""FastAPI application factory — routers, exception handlers, and startup."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import setup_logging
from app.routers import email, summarize, translate
from app.services.llm import LLMError

# Configure logging before anything else so all subsequent loggers inherit it.
setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "A production-quality REST API that exposes three AI-powered endpoints — "
        "text summarization, translation, and email generation — backed by a Groq LLM. "
        "Swap the provider by editing `app/services/llm.py` only."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------

app.include_router(summarize.router)
app.include_router(translate.router)
app.include_router(email.router)


# ---------------------------------------------------------------------------
# Exception handlers
# ---------------------------------------------------------------------------


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Return a clean 422 with a human-readable detail instead of FastAPI's default."""
    logger.warning("Validation error on %s %s: %s", request.method, request.url.path, exc.errors())
    return JSONResponse(
        status_code=422,
        content={"error": "Validation error", "detail": str(exc.errors())},
    )


@app.exception_handler(LLMError)
async def llm_error_handler(request: Request, exc: LLMError) -> JSONResponse:
    """Turn LLMError into a structured JSON response with the correct HTTP status."""
    logger.error("LLM error on %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "LLM provider error", "detail": str(exc)},
    )


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all handler — never leaks stack traces to the client."""
    logger.exception("Unexpected error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": "An unexpected error occurred."},
    )


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


@app.get(
    "/health",
    summary="Health check",
    description="Returns `{\"status\": \"ok\"}` when the service is up.",
    tags=["Utility"],
)
def health() -> dict[str, str]:
    """Simple liveness probe used by load balancers and monitoring tools."""
    logger.debug("GET /health")
    return {"status": "ok"}
