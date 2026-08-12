import streamlit as st


def render_navbar():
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
        unsafe_allow_html=True,
    )
