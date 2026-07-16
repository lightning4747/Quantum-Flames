"""FastAPI application entry point."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import get_settings
from backend.routers.flames import router as flames_router

cfg = get_settings()

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Quantum FLAMES API",
    description=(
        "A FLAMES-style compatibility engine powered by a real quantum circuit. "
        "Same names → same result, every time."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[cfg.FRONTEND_ORIGIN, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(flames_router)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    """Health check — returns ok when the API is reachable."""
    return {"status": "ok"}
