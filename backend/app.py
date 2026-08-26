"""Resumind AI — FastAPI application factory.

Creates and configures the FastAPI app instance, includes the versioned
API router, and sets up CORS for the Streamlit frontend.

Run directly with:
    uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes import router as api_router


def create_app() -> FastAPI:
    """Build and return the configured FastAPI application."""
    application = FastAPI(
        title="Resumind AI API",
        description="AI-powered resume analysis backend",
        version="0.1.0",
    )

    # Allow the Streamlit frontend (port 8501) to call us
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Streamlit dev server
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount all /api/v1/ routes
    application.include_router(api_router, prefix="/api/v1")

    return application


app = create_app()
