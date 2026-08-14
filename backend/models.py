"""Pydantic models for the Resumind AI backend.

Every request and response flowing through the /api/v1/ routes is validated
by one of these models.  The same models are used by the Streamlit frontend
to parse API responses, so they serve as the single contract between the two
sides.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Sub-models (shared building blocks)
# ---------------------------------------------------------------------------

class SubScores(BaseModel):
    """Individual scoring dimensions returned by Gemini."""

    formatting: int = Field(0, ge=0, le=100, description="Formatting quality score (0-100)")
    clarity: int = Field(0, ge=0, le=100, description="Clarity & readability score (0-100)")
    impact: int = Field(0, ge=0, le=100, description="Impact & achievements score (0-100)")
    keyword_relevance: int = Field(0, ge=0, le=100, description="Keyword relevance score (0-100)")


class Recommendation(BaseModel):
    """A single numbered recommendation from the AI."""

    num: str = Field(..., description="Display number, e.g. '01'")
    title: str = Field(..., max_length=70, description="Short title (first sentence, truncated)")
    desc: str = Field(..., description="Full recommendation text")


class UsageMetrics(BaseModel):
    """Performance and token-usage telemetry for a single analysis run."""

    total_time_seconds: float = Field(0.0, description="Wall-clock time for the full analysis pipeline")
    extraction_time_seconds: float = Field(0.0, description="Time spent on text extraction (CPU-bound)")
    analysis_time_seconds: float = Field(0.0, description="Time spent on AI analysis (I/O-bound)")
    prompt_tokens: int = Field(0, ge=0, description="Tokens in the prompt sent to Gemini")
    completion_tokens: int = Field(0, ge=0, description="Tokens in the Gemini response")
    total_tokens: int = Field(0, ge=0, description="Total tokens consumed (prompt + completion)")


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class AnalysisRequest(BaseModel):
    """Body for POST /api/v1/analyze — send already-extracted text."""

    resume_text: str = Field(..., min_length=1, description="Plain text extracted from the resume")
    file_name: str = Field(..., min_length=1, description="Original file name for logging")
    job_role: Optional[str] = Field(None, description="Target job role for tailored evaluation")
    api_key: Optional[str] = Field(None, description="Gemini API key (overrides server default)")


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class ExtractionResponse(BaseModel):
    """Returned by POST /api/v1/extract."""

    file_name: str
    resume_text: str
    char_count: int = Field(0, ge=0, description="Length of extracted text in characters")
    extraction_time_seconds: float = Field(0.0, description="Time taken for extraction")


class AnalysisResponse(BaseModel):
    """Returned by POST /api/v1/analyze and /api/v1/analyze-resume."""

    ats_score: int = Field(0, ge=0, le=100)
    quality_score: float = Field(0.0, ge=0.0, le=10.0)
    skills_count: int = Field(0, ge=0)
    experience_level: str = "Entry Level"
    summary: str = ""
    strengths: list[str] = Field(default_factory=list)
    areas_to_improve: list[str] = Field(default_factory=list)
    recommendations: list[Recommendation] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    sub_scores: SubScores = Field(default_factory=SubScores)
    usage: UsageMetrics = Field(default_factory=UsageMetrics)


class AnalysisRecord(BaseModel):
    """A stored analysis — wraps AnalysisResponse with metadata."""

    id: str = Field(..., description="Unique analysis ID (UUID4 hex)")
    file_name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    result: AnalysisResponse


class HealthResponse(BaseModel):
    """Returned by GET /api/v1/health."""

    status: str = "ok"
    version: str = "0.1.0"
