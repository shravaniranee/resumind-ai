"""Async resume analysis service.

Combines the logic from the original three files into one module:
  - heuristics.py         → detect_skills(), estimate_experience_level()
  - gemini_analyzer.py    → _analyze_with_gemini()  (now async)
  - analyzer.py           → analyze_resume_async()   (now async)

The business logic is **identical** to the originals.  The only changes are:
  1. Gemini call uses ``client.aio.models.generate_content()`` (async I/O)
  2. Heuristic functions (CPU-bound) run via ``run_in_executor`` (thread pool)
  3. Token usage is extracted from ``response.usage_metadata``
  4. Returns Pydantic models instead of raw dicts
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import time
from typing import Optional

from groq import AsyncGroq

from backend.config import GROQ_API_KEY, MODEL_NAME, PROMPT_TEMPLATE
from backend.models import (
    AnalysisResponse,
    Recommendation,
    SubScores,
    UsageMetrics,
)
from core.logger import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Heuristics — identical logic from services/analysis/heuristics.py
# ---------------------------------------------------------------------------

SKILLS_LIBRARY = [
    "python", "javascript", "typescript", "java", "c++", "c#", "ruby", "go", "rust", "php", "swift", "kotlin", "scala",
    "react", "angular", "vue", "next.js", "nextjs", "svelte", "html", "css", "tailwind", "bootstrap", "jquery",
    "node.js", "nodejs", "express", "django", "flask", "fastapi", "spring", "rails", "sql", "postgresql", "mysql",
    "mongodb", "redis", "elasticsearch", "sqlite", "graphql",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "jenkins", "git", "github", "gitlab", "cicd", "ci/cd",
    "machine learning", "tensorflow", "pytorch", "keras", "scikit-learn", "numpy", "pandas", "data science",
    "nlp", "computer vision", "opencv", "spark", "hadoop", "tableau", "power bi",
    "project management", "agile", "scrum", "product management", "jira", "figma", "ui/ux", "product design"
]


def detect_skills(text_lower: str) -> list:
    detected_skills = []
    for skill in SKILLS_LIBRARY:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if skill in ["c++", "c#"]:
            pattern = re.escape(skill)
        if re.search(pattern, text_lower):
            if skill in ["aws", "gcp", "sql", "cicd", "ci/cd", "nlp", "ui/ux", "html", "css", "api"]:
                display_name = skill.upper()
            elif skill in ["next.js", "nextjs"]:
                display_name = "Next.js"
            elif skill in ["node.js", "nodejs"]:
                display_name = "Node.js"
            else:
                display_name = skill.title()
            detected_skills.append(display_name)

    detected_skills = list(set(detected_skills))
    if not detected_skills:
        detected_skills = ["Communication", "Problem Solving", "Teamwork", "Adaptability"]
    return detected_skills


def estimate_experience_level(text_lower: str) -> str:
    experience_level = "Entry Level"
    senior_kws = ["senior", "sr.", "lead", "architect", "manager", "director", "principal"]
    senior_hits = sum(1 for kw in senior_kws if kw in text_lower)

    years_matches = re.findall(r'(\d+)\+?\s*years?', text_lower)
    max_years = 0
    for m in years_matches:
        try:
            val = int(m)
            if val < 30:
                max_years = max(max_years, val)
        except ValueError:
            pass

    if max_years >= 8 or senior_hits >= 3:
        experience_level = "Senior / Lead"
    elif max_years >= 3 or senior_hits >= 1:
        experience_level = "Intermediate"
    elif "intern" in text_lower or "student" in text_lower:
        experience_level = "Junior / Intern"

    return experience_level


# ---------------------------------------------------------------------------
# Groq analysis — now using the Groq SDK with JSON mode
# ---------------------------------------------------------------------------

def _empty_result(error_message: str = None, success: bool = False) -> dict:
    """Return a zeroed-out result dict on failure."""
    return {
        "success": success,
        "error_message": error_message,
        "overall_score": 0,
        "sub_scores": {"formatting": 0, "clarity": 0, "impact": 0, "keyword_relevance": 0},
        "candidate_summary": "",
        "key_strengths": [],
        "weaknesses": [],
        "actionable_suggestions": [],
    }


async def _analyze_with_groq(
    resume_text: str,
    job_role: Optional[str] = None,
    api_key: Optional[str] = None,
) -> tuple[dict, UsageMetrics]:
    """Call Groq asynchronously and return (result_dict, usage_metrics).

    Uses the Groq Python SDK with JSON mode.
    Token counts are extracted from the Groq completion response.
    """
    usage = UsageMetrics()

    if not resume_text or not resume_text.strip():
        return _empty_result(error_message="Resume text is empty."), usage

    resolved_key = api_key or GROQ_API_KEY or os.environ.get("GROQ_API_KEY")
    if not resolved_key:
        logger.error("API key not found for Groq analysis.")
        return _empty_result(
            error_message="API key not found. Please set GROQ_API_KEY in your .env file."
        ), usage

    job_role_line = (
        f"The candidate is targeting this role: {job_role}. Evaluate relevance accordingly."
        if job_role else ""
    )
    prompt = PROMPT_TEMPLATE.format(resume_text=resume_text, job_role_line=job_role_line)

    try:
        logger.info(f"Sending async request to Groq using model: {MODEL_NAME}")
        t0 = time.perf_counter()

        client = AsyncGroq(api_key=resolved_key)
        
        from backend.config import RESPONSE_SCHEMA
        
        response = await client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": f"You are a helpful assistant. Output must be in JSON format matching this schema exactly:\n{json.dumps(RESPONSE_SCHEMA, indent=2)}"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model=MODEL_NAME,
            response_format={"type": "json_object"},
        )

        elapsed = time.perf_counter() - t0

        # Extract token usage from response
        if hasattr(response, "usage") and response.usage:
            usage = UsageMetrics(
                analysis_time_seconds=round(elapsed, 4),
                prompt_tokens=response.usage.prompt_tokens or 0,
                completion_tokens=response.usage.completion_tokens or 0,
                total_tokens=response.usage.total_tokens or 0,
            )
        else:
            usage = UsageMetrics(analysis_time_seconds=round(elapsed, 4))

        response_text = response.choices[0].message.content
        data = json.loads(response_text)
        return {"success": True, "error_message": None, **data}, usage

    except json.JSONDecodeError:
        logger.error(f"Malformed JSON response from Groq: {response_text[:200]}")
        return _empty_result(error_message=f"Malformed response: {response_text[:200]}"), usage

    except Exception as e:
        msg = str(e).lower()
        logger.error(f"Groq API exception: {str(e)}")
        if "api key" in msg or "unauthorized" in msg or "permission" in msg or "authentication" in msg:
            return _empty_result(error_message="Invalid API key. Please check and try again."), usage
        if "quota" in msg or "rate" in msg or "resource_exhausted" in msg:
            return _empty_result(error_message="Rate limit reached. Please try again shortly."), usage
        return _empty_result(error_message="Something went wrong connecting to Groq. Please try again."), usage


# ---------------------------------------------------------------------------
# Orchestrator — same logic as analyzer.py, now async + returns Pydantic model
# ---------------------------------------------------------------------------

async def analyze_resume_async(
    text: str,
    file_name: str,
    job_role: Optional[str] = None,
    api_key: Optional[str] = None,
) -> AnalysisResponse:
    """Analyse a resume: run heuristics (CPU, thread pool) + Gemini (async I/O).

    This is the single entry point called by the FastAPI routes.
    The business logic is identical to the original ``analyze_resume()``.
    """
    t_total_start = time.perf_counter()
    logger.info(f"Starting analysis for {file_name}")

    if not text or len(text.strip()) < 50:
        logger.warning(f"Resume text is empty or too short for {file_name}. Using default text.")
        text = "This is a default blank resume file."

    text_lower = text.lower()
    loop = asyncio.get_running_loop()

    # Run CPU-bound heuristics in thread pool
    skills = await loop.run_in_executor(None, detect_skills, text_lower)
    experience_level = await loop.run_in_executor(None, estimate_experience_level, text_lower)

    # Run async Groq I/O call
    groq_result, usage = await _analyze_with_groq(text, job_role=job_role, api_key=api_key)

    if not groq_result.get("success"):
        logger.error(f"Groq analysis failed: {groq_result.get('error_message')}")
        raise RuntimeError(groq_result.get("error_message") or "Resume analysis failed.")

    logger.info(
        f"Analysis completed successfully for {file_name}. "
        f"Overall ATS score: {groq_result.get('overall_score', 0)}"
    )

    sub_scores_data = groq_result.get("sub_scores", {})
    if not isinstance(sub_scores_data, dict):
        sub_scores_data = {}
        
    for key in ['formatting', 'clarity', 'impact', 'keyword_relevance']:
        if key not in sub_scores_data:
            sub_scores_data[key] = 0

    ats_score = groq_result.get("overall_score", 0)
    quality_score = round(ats_score / 10, 1)

    recommendations = [
        Recommendation(
            num=f"{i + 1:02d}",
            title=suggestion.split(".")[0][:70],
            desc=suggestion,
        )
        for i, suggestion in enumerate(groq_result.get("actionable_suggestions", []))
    ]

    # Calculate total time
    total_elapsed = time.perf_counter() - t_total_start
    usage.total_time_seconds = round(total_elapsed, 4)

    return AnalysisResponse(
        ats_score=ats_score,
        quality_score=quality_score,
        skills_count=len(skills),
        experience_level=experience_level,
        summary=groq_result.get("candidate_summary", "No summary provided."),
        strengths=groq_result.get("key_strengths", []),
        areas_to_improve=groq_result.get("weaknesses", []),
        recommendations=recommendations,
        skills=skills,
        sub_scores=SubScores(**sub_scores_data),
        usage=usage,
    )
