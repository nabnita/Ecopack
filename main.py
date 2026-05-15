"""
EcoPack — Main Application Entry Point
FastAPI application factory with routing, middleware, and static files.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
import uvicorn

from app.core.config import get_settings
from app.core.logging import logger
from app.core.exceptions import (
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler,
)
from app.api import predict, optimize, alternatives, dimensions, chat, pages

settings = get_settings()

# ─── App Factory ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="EcoPack — Sustainable Packaging AI",
    description=(
        "An AI-powered platform for sustainable packaging recommendations. "
        "Predicts materials, optimizes scores, finds alternatives, calculates dimensions, "
        "and provides AI-powered packaging guidance via Google Gemini."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─── Middleware ────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Exception Handlers ───────────────────────────────────────────────────────

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# ─── Static Files ─────────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory=str(settings.static_dir)), name="static")

# ─── Routers ──────────────────────────────────────────────────────────────────

# API routes
app.include_router(predict.router, prefix="/api", tags=["ML Prediction"])
app.include_router(optimize.router, prefix="/api", tags=["Optimization"])
app.include_router(alternatives.router, prefix="/api", tags=["Alternatives"])
app.include_router(dimensions.router, prefix="/api", tags=["Dimensions"])
app.include_router(chat.router, prefix="/api", tags=["AI Chatbot"])

# Page routes (Jinja2)
app.include_router(pages.router, tags=["Pages"])


# ─── Health Check ─────────────────────────────────────────────────────────────

@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "app": settings.app_name,
        "env": settings.app_env,
        "version": "1.0.0",
        "gemini_configured": bool(
            settings.gemini_api_key and settings.gemini_api_key != "your-gemini-api-key-here"
        ),
    }


# ─── Startup / Shutdown Events ────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    logger.info(f"[EcoPack] Starting on {settings.app_host}:{settings.app_port}")
    logger.info(f"   Environment : {settings.app_env}")
    logger.info(f"   Gemini Model: {settings.gemini_model}")
    gemini_ok = settings.gemini_api_key and settings.gemini_api_key != "your-gemini-api-key-here"
    status = "Configured" if gemini_ok else "Not configured (chatbot uses fallback)"
    logger.info(f"   Gemini API  : {status}")
    logger.info(f"   Model path  : {settings.model_full_path}")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("EcoPack shutting down...")


# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug,
        log_level="debug" if settings.debug else "info",
    )
