import streamlit as st

from apps.streamlit.utils.html import render_html


def render_results():
    # 4. Results View
    res = st.session_state.analysis_results
    
    # SVG progress ring calculations (dasharray = 239 for r=38)
    score = res['ats_score']
    stroke_offset = 239 * (1 - score/100)
    sub_scores = res['sub_scores']
    
    # Block 1: Dashboard Header, 4 Metrics, and ATS Ring / Summary Row
    render_html(f"""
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
            <div class="ats-visual-container" style="justify-content: flex-start; align-items: stretch; height: 100%;">
                <div style="display: flex; align-items: center; justify-content: center; gap: 2rem; width: 100%; border-bottom: 1px solid var(--surface-border); padding-bottom: 1.5rem; margin-bottom: 1.5rem;">
                    <svg class="progress-ring" width="100" height="100">
                        <circle class="progress-ring__background" stroke="#1f293d" stroke-width="6" fill="transparent" r="38" cx="50" cy="50"/>
                        <circle class="progress-ring__circle" stroke="#6366f1" stroke-width="6" stroke-dasharray="239" stroke-dashoffset="{stroke_offset}" stroke-linecap="round" fill="transparent" r="38" cx="50" cy="50"/>
                    </svg>
                    <div style="text-align: left;">
                        <div style="font-size: 2.25rem; font-weight: 800; color: #ffffff; line-height: 1;">{score} <span style="font-size: 1.15rem; color: #94a3b8; font-weight: 500;">/ 100</span></div>
                        <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; color: #6366f1; margin-top: 0.25rem; font-weight: 600;">ATS SCORE</div>
                    </div>
                </div>
                
                <!-- Sub-scores list with custom progress bars -->
                <div style="display: flex; flex-direction: column; gap: 0.85rem; width: 100%;">
                    <div>
                        <div style="display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 0.25rem;">
                            <span style="color: #94a3b8; font-weight: 500;">Formatting</span>
                            <span style="color: #ffffff; font-weight: 600;">{sub_scores['formatting']}%</span>
                        </div>
                        <div style="background-color: #1f293d; border-radius: 9999px; height: 6px; overflow: hidden;">
                            <div style="background: linear-gradient(90deg, #6366f1, #818cf8); height: 100%; width: {sub_scores['formatting']}%; border-radius: 9999px;"></div>
                        </div>
                    </div>
                    <div>
                        <div style="display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 0.25rem;">
                            <span style="color: #94a3b8; font-weight: 500;">Clarity & Readability</span>
                            <span style="color: #ffffff; font-weight: 600;">{sub_scores['clarity']}%</span>
                        </div>
                        <div style="background-color: #1f293d; border-radius: 9999px; height: 6px; overflow: hidden;">
                            <div style="background: linear-gradient(90deg, #6366f1, #818cf8); height: 100%; width: {sub_scores['clarity']}%; border-radius: 9999px;"></div>
                        </div>
                    </div>
                    <div>
                        <div style="display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 0.25rem;">
                            <span style="color: #94a3b8; font-weight: 500;">Impact & Achievements</span>
                            <span style="color: #ffffff; font-weight: 600;">{sub_scores['impact']}%</span>
                        </div>
                        <div style="background-color: #1f293d; border-radius: 9999px; height: 6px; overflow: hidden;">
                            <div style="background: linear-gradient(90deg, #6366f1, #818cf8); height: 100%; width: {sub_scores['impact']}%; border-radius: 9999px;"></div>
                        </div>
                    </div>
                    <div>
                        <div style="display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 0.25rem;">
                            <span style="color: #94a3b8; font-weight: 500;">Keyword Relevance</span>
                            <span style="color: #ffffff; font-weight: 600;">{sub_scores['keyword_relevance']}%</span>
                        </div>
                        <div style="background-color: #1f293d; border-radius: 9999px; height: 6px; overflow: hidden;">
                            <div style="background: linear-gradient(90deg, #6366f1, #818cf8); height: 100%; width: {sub_scores['keyword_relevance']}%; border-radius: 9999px;"></div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="metric-card" style="justify-content: flex-start; height: 100%;">
                <div class="block-title">✦ AI Resume Summary</div>
                <p class="summary-text">{res['summary']}</p>
            </div>
        </div>
        """)
    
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
    
    render_html(f"""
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
        """)
    
    # Performance metrics extraction
    usage = res.get('usage', {})
    total_time = usage.get('total_time_seconds', 0.0)
    extraction_time = usage.get('extraction_time_seconds', 0.0)
    analysis_time = usage.get('analysis_time_seconds', 0.0)
    prompt_tokens = usage.get('prompt_tokens', 0)
    completion_tokens = usage.get('completion_tokens', 0)
    total_tokens = usage.get('total_tokens', 0)
    
    # Block 3: Performance Metrics Card
    render_html(f"""
        <div class="dashboard-block">
            <div class="block-title" style="margin-bottom: 1rem;">✦ Analysis Performance</div>
            <div class="performance-card">
                <div class="perf-col">
                    <div class="perf-label">⏱ Total Time</div>
                    <div class="perf-value">{total_time}s</div>
                    <div class="perf-sub">{extraction_time}s extract · {analysis_time}s AI</div>
                </div>
                <div class="perf-col">
                    <div class="perf-label">📊 Tokens Used</div>
                    <div class="perf-value">{total_tokens:,} total</div>
                    <div class="perf-sub">{prompt_tokens:,} prompt · {completion_tokens:,} completion</div>
                </div>
            </div>
        </div>
        """)
    
    # Block 4: Final CTA Section Header
    render_html("""
        <div class="final-cta-container">
            <div class="final-cta-title">Ready to improve your resume?</div>
        </div>
        """)
    
    # Center-aligned Analyze Another Resume Action Button
    btn_cols = st.columns([1, 2, 1])
    with btn_cols[1]:
        if st.button("Analyze Another Resume →", key="restart_btn", type="primary", use_container_width=True):
            st.session_state.step = "welcome"
            st.session_state.uploaded_file_data = None
            st.session_state.analysis_results = None
            st.session_state.uploader_key += 1
            st.rerun()
