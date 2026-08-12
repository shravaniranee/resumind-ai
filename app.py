"""Resumind AI — application entry point.

Run locally with:

    streamlit run app.py

This thin launcher does two important things before any UI or service
code is imported:

1. Keeps the repository root on sys.path. Because this file lives at the
   project root, running it puts the root on the path, so the `apps`,
   `services`, and `core` packages all import cleanly.
2. Loads environment variables first. The extraction layer reads
   GEMINI_API_KEY at import time, so load_dotenv() must run before the
   Streamlit UI (which imports the services) is imported.
"""
from dotenv import load_dotenv

load_dotenv()

from apps.streamlit.main import run

run()
