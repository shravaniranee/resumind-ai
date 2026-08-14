import time

import streamlit as st

from services.extraction.parser import extract_resume_text
from services.analysis.analyzer import analyze_resume


def render_processing():
    # 3. Processing state container
    progress_placeholder = st.empty()
    
    # Run the steps simulation
    steps = [
        "Reading resume",
        "Extracting experience",
        "Identifying skills",
        "Generating career insights"
    ]
    
    for i in range(len(steps)):
        html_steps = []
        for j in range(len(steps)):
            if j < i:
                html_steps.append(f'<div class="processing-step"><span class="step-icon-check">✓</span> <span class="step-text-check">{steps[j]}</span></div>')
            elif j == i:
                html_steps.append(f'<div class="processing-step"><span class="step-icon-pending">◉</span> <span class="step-text-pending">{steps[j]}...</span></div>')
            else:
                html_steps.append(f'<div class="processing-step"><span class="step-icon-waiting">○</span> <span class="step-text-waiting">{steps[j]}</span></div>')
                
        steps_list_html = "\n".join(html_steps)
        progress_placeholder.markdown(
            f"""
            <div class="processing-container">
                <div class="processing-header">
                    Analyzing your resume
                </div>
                <div>
                    {steps_list_html}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        time.sleep(1.0 if i == 1 or i == 3 else 0.7)
        
    # Perform actual extraction and analysis
    try:
        file = st.session_state.uploaded_file_data
        job_role = st.session_state.get("job_role", "")
        api_key = st.session_state.get("gemini_api_key", None)
        
        resume_text, ext_time, ext_tokens = extract_resume_text(file, api_key=api_key)
        results = analyze_resume(
            resume_text, 
            file.name, 
            job_role=job_role, 
            api_key=api_key,
            extraction_time=ext_time,
            extraction_tokens=ext_tokens
        )
        st.session_state.analysis_results = results
        st.session_state.step = "results"
        st.rerun()
    except Exception as e:
        st.error(f"Failed to analyze resume: {str(e)}")
        st.session_state.step = "welcome"
        st.session_state.uploaded_file_data = None
        st.session_state.uploader_key += 1
        time.sleep(3)
        st.rerun()

