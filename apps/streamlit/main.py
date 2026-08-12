"""Streamlit UI orchestration for Resumind AI.

Sets up the page, injects styles, renders the sidebar and navbar, then
routes to the correct view based on the current step in session state.
"""
from pathlib import Path

import streamlit as st

from apps.streamlit.utils.html import local_css
from apps.streamlit.components.sidebar import render_sidebar
from apps.streamlit.components.navbar import render_navbar
from apps.streamlit.components.hero_upload import render_hero_upload
from apps.streamlit.components.processing import render_processing
from apps.streamlit.components.results import render_results
from core.logger import get_logger

logger = get_logger(__name__)

STYLES_PATH = Path(__file__).parent / "styles" / "styles.css"


def _init_session_state():
    """Initialise session state variables on first run."""
    defaults = {
        "step": "welcome",  # welcome, upload_ready, analyzing, results
        "uploaded_file_data": None,
        "analysis_results": None,
        "uploader_key": 0,
        "job_role": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def run():
    """Entry point called by the root-level app.py launcher."""
    # set_page_config must be the first Streamlit call.
    st.set_page_config(
        page_title="Resumind AI — AI Resume Intelligence",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    local_css(STYLES_PATH)
    render_sidebar()
    _init_session_state()
    render_navbar()

    # --- STATE MACHINE ---
    step = st.session_state.step
    logger.info(f"Rendering view for step: {step}")
    if step in ("welcome", "upload_ready"):
        render_hero_upload()
    elif step == "analyzing":
        render_processing()
    elif step == "results":
        render_results()
