import os

import streamlit as st


def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 1rem 0;">
                <h3 style="color: #ffffff; font-family: 'Outfit', sans-serif; margin-bottom: 0.5rem; font-size: 1.2rem;">✦ Resumind Settings</h3>
                <p style="color: #94a3b8; font-size: 0.8rem; line-height: 1.4;">Configure API settings for the resume intelligence engine.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        env_key = os.environ.get("GEMINI_API_KEY")
        if env_key:
            st.success("🔑 API key loaded from environment")
            api_key_input = st.text_input("Override API Key (Optional)", type="password", help="Enter a custom Gemini API key to override the default key.")
            if api_key_input:
                st.session_state.gemini_api_key = api_key_input
            else:
                st.session_state.gemini_api_key = env_key
        else:
            api_key_input = st.text_input("Gemini API Key", type="password", help="Get your API key from https://aistudio.google.com/app/apikey")
            if api_key_input:
                st.session_state.gemini_api_key = api_key_input
                st.success("🔑 Key saved for session!")
            else:
                st.info("💡 Using local fallback analyzer. Enter a Gemini API key to unlock full AI resume intelligence.")
                st.session_state.gemini_api_key = ""
