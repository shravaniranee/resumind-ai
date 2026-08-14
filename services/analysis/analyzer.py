"""
Integration layer between:
  - heuristics.py         -> deterministic skill / experience-level detection
  - gemini_analyzer.py    -> Gemini-powered scoring & feedback engine

app.py only ever calls analyze_resume(text, file_name) — that contract is
unchanged, so app.py itself needs no edits.
"""
from services.analysis.heuristics import detect_skills, estimate_experience_level
from services.analysis.gemini_analyzer import analyze_with_gemini
from core.logger import get_logger

logger = get_logger(__name__)


def analyze_resume(
    text: str, 
    file_name: str, 
    job_role: str = None, 
    api_key: str = None,
    extraction_time: float = 0.0,
    extraction_tokens: dict = None
) -> dict:
    import time
    t_total_start = time.perf_counter()
    
    logger.info(f"Starting analysis for {file_name}")
    if not text or len(text.strip()) < 50:
        logger.warning(f"Resume text is empty or too short for {file_name}. Using default text.")
        text = "This is a default blank resume file."
    text_lower = text.lower()

    skills = detect_skills(text_lower)
    experience_level = estimate_experience_level(text_lower)

    gemini_result = analyze_with_gemini(text, job_role=job_role, api_key=api_key)

    if not gemini_result.get("success"):
        logger.error(f"Gemini analysis failed: {gemini_result.get('error_message')}")
        raise RuntimeError(gemini_result.get("error_message") or "Resume analysis failed.")
    
    logger.info(f"Analysis completed successfully for {file_name}. Overall ATS score: {gemini_result['overall_score']}")

    sub_scores = gemini_result["sub_scores"]
    ats_score = gemini_result["overall_score"]
    quality_score = round(ats_score / 10, 1)

    recommendations = [
        {
            "num": f"{i + 1:02d}",
            "title": suggestion.split(".")[0][:70],
            "desc": suggestion,
        }
        for i, suggestion in enumerate(gemini_result["actionable_suggestions"])
    ]

    analysis_tokens = gemini_result.get("tokens", {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    ext_tokens = extraction_tokens or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    
    usage = {
        "total_time_seconds": round(time.perf_counter() - t_total_start + extraction_time, 4),
        "extraction_time_seconds": round(extraction_time, 4),
        "analysis_time_seconds": round(gemini_result.get("analysis_time_seconds", 0.0), 4),
        "prompt_tokens": analysis_tokens["prompt_tokens"] + ext_tokens["prompt_tokens"],
        "completion_tokens": analysis_tokens["completion_tokens"] + ext_tokens["completion_tokens"],
        "total_tokens": analysis_tokens["total_tokens"] + ext_tokens["total_tokens"],
    }

    return {
        "ats_score": ats_score,
        "quality_score": quality_score,
        "skills_count": len(skills),
        "experience_level": experience_level,
        "summary": gemini_result["candidate_summary"],
        "strengths": gemini_result["key_strengths"],
        "areas_to_improve": gemini_result["weaknesses"],
        "recommendations": recommendations,
        "skills": skills,
        "sub_scores": sub_scores,
        "usage": usage,
    }