import streamlit as st


def render_hero_upload():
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
        
        # Target Job Role Input
        st.markdown(
            '<div style="max-width: 600px; margin: 0.5rem auto 1.5rem auto; padding: 0 0.5rem;">',
            unsafe_allow_html=True
        )
        job_role = st.text_input(
            "Target Job Role (Optional)",
            placeholder="e.g. Software Engineer, Product Manager, Data Analyst",
            help="Specifying a job role helps the AI evaluate keyword relevance and tailor suggestions for that role.",
            value=st.session_state.job_role
        )
        st.session_state.job_role = job_role
        st.markdown('</div>', unsafe_allow_html=True)
        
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

