"""Small HTML/CSS helpers shared across the Streamlit UI."""
import streamlit as st


def render_html(html: str):
    """Strip leading whitespace and blank lines so Markdown doesn't
    mistake deeply-indented HTML for a literal code block."""
    cleaned = "\n".join(
        line.strip() for line in html.strip().split("\n") if line.strip()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


def local_css(file_name):
    """Inject a local CSS file into the page."""
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
