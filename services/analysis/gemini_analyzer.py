import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from core.config import MODEL_NAME, PROMPT_TEMPLATE, RESPONSE_SCHEMA
from core.logger import get_logger

logger = get_logger(__name__)

load_dotenv()


import time

def _empty_result(error_message: str = None, success: bool = False) -> dict:
    return {
        "success": success,
        "error_message": error_message,
        "overall_score": 0,
        "sub_scores": {"formatting": 0, "clarity": 0, "impact": 0, "keyword_relevance": 0},
        "candidate_summary": "",
        "key_strengths": [],
        "weaknesses": [],
        "actionable_suggestions": [],
        "analysis_time_seconds": 0.0,
        "tokens": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    }


def analyze_with_gemini(resume_text: str, job_role: str = None, api_key: str = None) -> dict:
    if not resume_text or not resume_text.strip():
        return _empty_result(error_message="Resume text is empty.")

    api_key = api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        logger.error("API key not found for Gemini analysis.")
        return _empty_result(error_message="API key not found. Please set GEMINI_API_KEY in your .env file.")

    job_role_line = (
        f"The candidate is targeting this role: {job_role}. Evaluate relevance accordingly."
        if job_role else ""
    )
    prompt = PROMPT_TEMPLATE.format(resume_text=resume_text, job_role_line=job_role_line)
    

    try:
        logger.info(f"Sending request to Gemini using model: {MODEL_NAME}")
        t0 = time.perf_counter()
        
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=RESPONSE_SCHEMA,
            ),
        )
        
        elapsed = time.perf_counter() - t0
        
        tokens = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        if response.usage_metadata:
            tokens = {
                "prompt_tokens": response.usage_metadata.prompt_token_count or 0,
                "completion_tokens": response.usage_metadata.candidates_token_count or 0,
                "total_tokens": response.usage_metadata.total_token_count or 0,
            }
            
        data = json.loads(response.text)
        return {
            "success": True, 
            "error_message": None, 
            "analysis_time_seconds": elapsed,
            "tokens": tokens,
            **data
        }

    except json.JSONDecodeError:
        logger.error(f"Malformed JSON response from Gemini: {response.text[:200]}")
        return _empty_result(error_message=f"Malformed response: {response.text[:200]}")

    except Exception as e:
        msg = str(e).lower()
        logger.error(f"Gemini API exception: {str(e)}")
        if "api key" in msg or "unauthorized" in msg or "permission" in msg:
            return _empty_result(error_message="Invalid API key. Please check and try again.")
        if "quota" in msg or "rate" in msg or "resource_exhausted" in msg:
            return _empty_result(error_message="Rate limit reached. Please try again shortly.")
        return _empty_result(error_message="Something went wrong connecting to Gemini. Please try again.")