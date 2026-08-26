"""API routes for Resumind AI — mounted at /api/v1/.

All endpoints use Pydantic models from ``backend.models`` for automatic
request validation and response serialisation.
"""

from __future__ import annotations

import time
import uuid
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from backend.models import (
    AnalysisRecord,
    AnalysisRequest,
    AnalysisResponse,
    ExtractionResponse,
    HealthResponse,
)
from backend.services.extraction import extract_resume_text_async
from backend.services.analysis import analyze_resume_async
from backend.store import get_all_analyses, get_analysis_by_id, save_analysis
from core.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()

# Allowed file extensions
_ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def _validate_extension(filename: str) -> None:
    """Raise 400 if the file extension is not supported."""
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in _ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(_ALLOWED_EXTENSIONS)}",
        )


# ---------------------------------------------------------------------------
# GET /health
# ---------------------------------------------------------------------------

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse()


# ---------------------------------------------------------------------------
# POST /extract — upload file → extracted text
# ---------------------------------------------------------------------------

@router.post("/extract", response_model=ExtractionResponse)
async def extract_text(file: UploadFile = File(...)):
    """Extract text from an uploaded resume file (PDF, DOCX, or TXT).

    The extraction is CPU-bound and runs in a thread pool so the event
    loop is not blocked.
    """
    _validate_extension(file.filename)

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    logger.info(f"POST /extract — file: {file.filename}, size: {len(file_bytes)} bytes")

    try:
        result = await extract_resume_text_async(file_bytes, file.filename)
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        raise HTTPException(status_code=500, detail="Text extraction failed.")


# ---------------------------------------------------------------------------
# POST /analyze — send extracted text → analysis result
# ---------------------------------------------------------------------------

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_text(request: AnalysisRequest):
    """Analyse already-extracted resume text using heuristics + Gemini.

    The Gemini call is async I/O; heuristics run in a thread pool.
    """
    logger.info(f"POST /analyze — file: {request.file_name}, job_role: {request.job_role}")

    try:
        result = await analyze_resume_async(
            text=request.resume_text,
            file_name=request.file_name,
            job_role=request.job_role,
            api_key=request.api_key,
        )

        # Save to in-memory store
        record = AnalysisRecord(
            id=uuid.uuid4().hex,
            file_name=request.file_name,
            result=result,
        )
        save_analysis(record)

        return result
    except RuntimeError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(status_code=500, detail="Resume analysis failed.")


# ---------------------------------------------------------------------------
# POST /analyze-resume — upload file + analyze in one call (convenience)
# ---------------------------------------------------------------------------

@router.post("/analyze-resume", response_model=AnalysisResponse)
async def analyze_resume_full(
    file: UploadFile = File(...),
    job_role: Optional[str] = Form(None),
    api_key: Optional[str] = Form(None),
):
    """Upload a resume and get a full analysis in a single request.

    Combines extraction (CPU, thread pool) and analysis (async Gemini)
    into one convenient endpoint.
    """
    _validate_extension(file.filename)

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    logger.info(
        f"POST /analyze-resume — file: {file.filename}, "
        f"size: {len(file_bytes)} bytes, job_role: {job_role}"
    )

    try:
        # Step 1: Extract text (CPU-bound, thread pool)
        extraction = await extract_resume_text_async(file_bytes, file.filename)

        # Step 2: Analyse (async Gemini + CPU heuristics)
        result = await analyze_resume_async(
            text=extraction.resume_text,
            file_name=file.filename,
            job_role=job_role,
            api_key=api_key,
        )

        # Merge extraction time into usage metrics
        result.usage.extraction_time_seconds = extraction.extraction_time_seconds
        result.usage.total_time_seconds = round(
            extraction.extraction_time_seconds + result.usage.analysis_time_seconds,
            4,
        )

        # Save to in-memory store
        record = AnalysisRecord(
            id=uuid.uuid4().hex,
            file_name=file.filename,
            result=result,
        )
        save_analysis(record)

        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Full analysis failed: {e}")
        raise HTTPException(status_code=500, detail="Resume analysis failed.")


# ---------------------------------------------------------------------------
# GET /analyses — list all past analyses
# ---------------------------------------------------------------------------

@router.get("/analyses", response_model=list[AnalysisRecord])
async def list_analyses():
    """Return all past analyses from the in-memory store (newest first)."""
    return get_all_analyses()


# ---------------------------------------------------------------------------
# GET /analyses/{analysis_id} — get a specific analysis
# ---------------------------------------------------------------------------

@router.get("/analyses/{analysis_id}", response_model=AnalysisRecord)
async def get_analysis(analysis_id: str):
    """Retrieve a specific analysis by its unique ID."""
    record = get_analysis_by_id(analysis_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Analysis '{analysis_id}' not found.")
    return record
