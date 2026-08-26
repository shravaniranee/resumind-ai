"""Resumind AI — Streamlit frontend entry point.

Run locally with:

    streamlit run app.py

Or use the dual launcher to start both backend and frontend:

    uv run python run.py

This thin launcher loads environment variables, then hands off to the
Streamlit UI.  The frontend communicates with the FastAPI backend
(port 8000) via HTTP — make sure the backend is running first.
"""
from dotenv import load_dotenv

load_dotenv()

from apps.streamlit.main import run

run()
