MODEL_NAME = "gemini-flash-latest"

PROMPT_TEMPLATE = """You are an expert technical recruiter and resume reviewer with 15 years of experience screening candidates for tech roles.

Analyze the following resume text and return your evaluation as a JSON object ONLY — no markdown, no code fences, no extra commentary before or after.

Resume text:
\"\"\"
{resume_text}
\"\"\"

{job_role_line}

Rules:
- Base your evaluation only on the resume text provided.
- Be specific and actionable in suggestions (avoid generic advice like "improve formatting").
- If a target job role is given, weigh keyword_relevance based on how well the resume matches that role.
- overall_score and every field in sub_scores must be integers from 0 to 100 (0 = worst, 100 = best). Do not use a 0-10 scale.
- Return valid JSON only.
"""

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "overall_score": {"type": "integer"},
        "sub_scores": {
            "type": "object",
            "properties": {
                "formatting": {"type": "integer"},
                "clarity": {"type": "integer"},
                "impact": {"type": "integer"},
                "keyword_relevance": {"type": "integer"},
            },
            "required": ["formatting", "clarity", "impact", "keyword_relevance"],
        },
        "candidate_summary": {"type": "string"},
        "key_strengths": {"type": "array", "items": {"type": "string"}},
        "weaknesses": {"type": "array", "items": {"type": "string"}},
        "actionable_suggestions": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["overall_score", "sub_scores", "candidate_summary",
                 "key_strengths", "weaknesses", "actionable_suggestions"],
}