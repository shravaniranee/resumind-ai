import time
import streamlit as st
from parser import extract_resume_text
from analyzer import analyze_resume

# Page setup - Wide layout, dark-theme tab title and favicon
st.set_page_config(
    page_title="Resumind AI — AI Resume Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load CSS stylesheet
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css("styles.css")

# Initialize session state variables
if "step" not in st.session_state:
    st.session_state.step = "welcome"  # welcome, upload_ready, analyzing, results
if "uploaded_file_data" not in st.session_state:
    st.session_state.uploaded_file_data = None
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = None
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

# --- HEADER NAVIGATION ---
st.markdown(
    """
    <div class="navbar-container">
        <div class="navbar-logo">RESUMIND <span>AI</span></div>
        <div class="navbar-links">
            <span class="navbar-link" style="cursor: default;">Dashboard</span>
            <span class="navbar-link" style="cursor: default;">How It Works</span>
            <span class="navbar-link" style="cursor: default;">About</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# --- STATE MACHINE ---

if st.session_state.step == "welcome" or st.session_state.step == "upload_ready":
    # 1. Hero Section
    st.markdown(
        """
        <div class="hero-container">
            <div class="hero-eyebrow">AI Resume Intelligence</div>
            <h1 class="hero-headline">Turn your resume into career intelligence.</h1>
            <p class="hero-subtext">Get AI-powered insights into ATS readiness, strengths, weaknesses, skills and improvement opportunities.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # 2. Upload Box Flow
    if st.session_state.uploaded_file_data is None:
        # Render the file uploader dropzone
        uploaded_file = st.file_uploader(
            "Upload your resume",
            type=["pdf", "docx", "txt"],
            help="PDF, DOCX, or TXT · Max 10MB",
            label_visibility="collapsed",
            key=f"uploader_{st.session_state.uploader_key}"
        )
        
        if uploaded_file is not None:
            st.session_state.uploaded_file_data = uploaded_file
            st.session_state.step = "upload_ready"
            st.rerun()
            
        # Empty State Details
        st.markdown(
            """
            <div class="empty-state-container">
                <div class="empty-state-title">Your career intelligence starts here.</div>
                <div class="empty-state-text">Upload your resume to uncover actionable insights designed to get you shortlisted.</div>
                <div class="empty-state-list">
                    <div class="empty-state-item"><span>✦</span> Discover technical & soft skill gaps</div>
                    <div class="empty-state-item"><span>✦</span> Calculate your real ATS score compatibility</div>
                    <div class="empty-state-item"><span>✦</span> Identify critical areas to improve immediately</div>
                    <div class="empty-state-item"><span>✦</span> Receive step-by-step career intelligence</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    else:
        # File is ready - render custom details preview card and centered actions
        file = st.session_state.uploaded_file_data
        file_size_kb = len(file.getvalue()) / 1024
        file_size_display = f"{file_size_kb:.1f} KB"
        if file_size_kb > 1024:
            file_size_display = f"{file_size_kb/1024:.1f} MB"
            
        st.markdown(
            f"""
            <div class="upload-file-details">
                <div class="file-details-left">
                    <div class="file-icon">📄</div>
                    <div>
                        <div class="file-name">{file.name}</div>
                        <div class="file-size">{file_size_display}</div>
                    </div>
                </div>
                <div class="file-status-badge">✓ Resume ready</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Centered action buttons (Analyze and Reset)
        btn_cols = st.columns([1, 1])
        with btn_cols[0]:
            if st.button("✦ Analyze Resume", key="start_analysis_btn", type="primary", use_container_width=True):
                st.session_state.step = "analyzing"
                st.rerun()
        with btn_cols[1]:
            if st.button("Remove File", key="remove_file_btn", type="secondary", use_container_width=True):
                st.session_state.uploaded_file_data = None
                st.session_state.uploader_key += 1
                st.session_state.step = "welcome"
                st.rerun()

elif st.session_state.step == "analyzing":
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
        resume_text = extract_resume_text(file)
        results = analyze_resume(resume_text, file.name)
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

elif st.session_state.step == "results":
    # 4. Results View
    res = st.session_state.analysis_results
    
    # SVG progress ring calculations (dasharray = 314)
    score = res['ats_score']
    stroke_offset = 314 * (1 - score/100)
    
    # Block 1: Dashboard Header, 4 Metrics, and ATS Ring / Summary Row
    st.markdown(
        f"""
        <div class="section-header">
            <h2 class="section-title">Resume Intelligence</h2>
            <p class="section-subtitle">Your resume, analyzed by AI.</p>
        </div>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-label">ATS Score</div>
                <div class="metric-value-container">
                    <span class="metric-value">{res['ats_score']}</span>
                    <span class="metric-sub">/100</span>
                </div>
                <div class="metric-meta strong">Strong compatibility</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Resume Quality</div>
                <div class="metric-value-container">
                    <span class="metric-value">{res['quality_score']}</span>
                    <span class="metric-sub">/10</span>
                </div>
                <div class="metric-meta">Good structure</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Skills</div>
                <div class="metric-value-container">
                    <span class="metric-value">{res['skills_count']}</span>
                </div>
                <div class="metric-meta">Core technologies</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Experience</div>
                <div class="metric-value-container">
                    <span class="metric-value" style="font-size: 1.5rem; line-height: 1.5; font-weight:700;">{res['experience_level']}</span>
                </div>
                <div class="metric-meta">Skill level timeline</div>
            </div>
        </div>
        
        <div class="dashboard-row-two-col">
            <div class="ats-visual-container">
                <svg class="progress-ring" width="140" height="140">
                    <circle class="progress-ring__background" stroke="#1f293d" stroke-width="8" fill="transparent" r="50" cx="70" cy="70"/>
                    <circle class="progress-ring__circle" stroke="#6366f1" stroke-width="8" stroke-dasharray="314" stroke-dashoffset="{stroke_offset}" stroke-linecap="round" fill="transparent" r="50" cx="70" cy="70"/>
                </svg>
                <div style="text-align: center; margin-top: 1rem;">
                    <div style="font-size: 1.85rem; font-weight: 700; color: #ffffff;">{score} <span style="font-size: 1rem; color: #94a3b8;">/ 100</span></div>
                    <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; color: #6366f1; margin-top: 0.25rem; font-weight: 600;">ATS SCORE</div>
                </div>
            </div>
            
            <div class="metric-card" style="justify-content: flex-start; height: 100%;">
                <div class="block-title">✦ AI Resume Summary</div>
                <p class="summary-text">{res['summary']}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Block 2: Strengths/Weaknesses Row, AI Recommendations List, and Detected Skills Badges
    strengths_html = "\n".join([f'<div class="list-item-strength"><span class="list-icon-strength">✓</span> <span>{item}</span></div>' for item in res['strengths']])
    improvements_html = "\n".join([f'<div class="list-item-weakness"><span class="list-icon-weakness">•</span> <span>{item}</span></div>' for item in res['areas_to_improve']])
    
    recs_list = []
    for r in res['recommendations']:
        rec_html = f"""
        <div class="rec-item">
            <div class="rec-number">{r['num']}</div>
            <div class="rec-content">
                <div class="rec-title">{r['title']}</div>
                <div class="rec-desc">{r['desc']}</div>
            </div>
        </div>
        """
        recs_list.append(rec_html)
    recs_all_html = "\n".join(recs_list)
    
    badges_html = "\n".join([f'<div class="skill-badge">{s}</div>' for s in res['skills']])
    
    st.markdown(
        f"""
        <div class="dashboard-row-two-col">
            <div class="dashboard-block">
                <div class="block-title">Key Strengths</div>
                <div class="list-container">
                    {strengths_html}
                </div>
            </div>
            <div class="dashboard-block">
                <div class="block-title">Areas to Improve</div>
                <div class="list-container">
                    {improvements_html}
                </div>
            </div>
        </div>
        
        <div class="dashboard-block">
            <div class="block-title">AI Recommendations</div>
            <p style="color: var(--text-secondary); font-size: 0.95rem; margin-top: -0.5rem; margin-bottom: 1.5rem;">Actionable improvements based on your resume.</p>
            <div class="recs-container">
                {recs_all_html}
            </div>
        </div>
        
        <div class="dashboard-block">
            <div class="block-title">Detected Skills</div>
            <div class="skills-container">
                {badges_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Block 3: Final CTA Section Header
    st.markdown(
        """
        <div class="final-cta-container">
            <div class="final-cta-title">Ready to improve your resume?</div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Center-aligned Analyze Another Resume Action Button
    btn_cols = st.columns([1, 2, 1])
    with btn_cols[1]:
        if st.button("Analyze Another Resume →", key="restart_btn", type="primary", use_container_width=True):
            st.session_state.step = "welcome"
            st.session_state.uploaded_file_data = None
            st.session_state.analysis_results = None
            st.session_state.uploader_key += 1
            st.rerun()
