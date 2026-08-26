"""HTTP API client for the Streamlit frontend.

Replaces the old direct service imports. Communicates with the FastAPI backend.
Streamlit is synchronous, so we use the synchronous httpx.Client.
"""

import httpx

API_BASE = "http://localhost:8000/api/v1"

# Create a shared sync client with longer timeouts for AI generation
client = httpx.Client(timeout=60.0)


def extract_resume(file_bytes: bytes, file_name: str) -> dict:
    """POST /api/v1/extract with multipart file upload."""
    files = {"file": (file_name, file_bytes, "application/octet-stream")}
    response = client.post(f"{API_BASE}/extract", files=files)
    
    if response.status_code != 200:
        raise RuntimeError(f"Extraction failed ({response.status_code}): {response.text}")
    return response.json()


def analyze_resume(resume_text: str, file_name: str, job_role: str = None, api_key: str = None) -> dict:
    """POST /api/v1/analyze with JSON body."""
    payload = {
        "resume_text": resume_text,
        "file_name": file_name,
        "job_role": job_role,
        "api_key": api_key,
    }
    response = client.post(f"{API_BASE}/analyze", json=payload)
    
    if response.status_code != 200:
        raise RuntimeError(f"Analysis failed ({response.status_code}): {response.text}")
    return response.json()


def analyze_resume_full(file_bytes: bytes, file_name: str, job_role: str = None, api_key: str = None) -> dict:
    """POST /api/v1/analyze-resume (single combined call)."""
    files = {"file": (file_name, file_bytes, "application/octet-stream")}
    data = {}
    if job_role:
        data["job_role"] = job_role
    if api_key:
        data["api_key"] = api_key
        
    response = client.post(f"{API_BASE}/analyze-resume", files=files, data=data)
    
    if response.status_code != 200:
        raise RuntimeError(f"Analysis failed ({response.status_code}): {response.text}")
    return response.json()


def check_health() -> bool:
    """GET /api/v1/health."""
    try:
        response = client.get(f"{API_BASE}/health", timeout=2.0)
        return response.status_code == 200
    except httpx.RequestError:
        return False
