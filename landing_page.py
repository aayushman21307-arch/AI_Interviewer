from pathlib import Path

import streamlit as st


def render_landing_page() -> None:
    landing_dir = Path(__file__).resolve().parent / "landing"
    page = (landing_dir / "index.html").read_text(encoding="utf-8")
    styles = (landing_dir / "styles.css").read_text(encoding="utf-8")
    script = (landing_dir / "script.js").read_text(encoding="utf-8")

    body_start = page.index("<body")
    body_start = page.index(">", body_start) + 1
    body_end = page.rindex("</body>")
    page_content = (
        f"<style>{styles}</style>"
        f"{page[body_start:body_end]}"
        f"<script>{script}</script>"
    )

    st.markdown(
        """
        <style>
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"],
        footer {
            display: none !important;
        }
        [data-testid="stMainBlockContainer"] {
            max-width: none !important;
            padding: 0 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.html(page_content, unsafe_allow_javascript=True)
