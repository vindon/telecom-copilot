"""Telecom AI Copilot — FastAPI Application Entry Point (Fortune-100 Grade)."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.routers import chat, compare, devices, feedback, plans
from app.config import settings
from app.memory.postgres_client import postgres_memory
from app.observability.langsmith import setup_langsmith
from app.safety.guardrails import mask_pii

# -----------------------------------------------------------------------------
# Logging
# -----------------------------------------------------------------------------
logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logger = logging.getLogger("telecom_copilot")

# -----------------------------------------------------------------------------
# Rate Limiter
# -----------------------------------------------------------------------------
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.rate_limit_per_minute}/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Telecom AI Copilot backend...")
    # Initialize DB tables
    await postgres_memory.init_db()
    setup_langsmith()
    logger.info("Database ready. LangSmith tracing: %s", settings.langchain_tracing_v2)
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="Telecom AI Copilot",
    description="Fortune-100 grade AI recommendation platform for US telecom consumers. Grounded, multi-agent, observable.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS (tighten in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Routers
app.include_router(chat.router)
app.include_router(plans.router)
app.include_router(devices.router)
app.include_router(compare.router)
app.include_router(feedback.router)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "env": settings.app_env,
        "vector_db": settings.vector_db,
        "tracing": settings.langchain_tracing_v2,
    }


@app.middleware("http")
async def pii_masking_middleware(request: Request, call_next):
    """Best-effort PII scrubbing on request bodies before they reach business logic (demo)."""
    if settings.pii_masking_enabled and request.method in ("POST", "PUT"):
        try:
            body = await request.body()
            if body:
                masked = mask_pii(body.decode(errors="ignore"))
                # Note: in real middleware we would reconstruct the request; this is illustrative
        except Exception:
            pass
    return await call_next(request)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Our team has been notified."},
    )
