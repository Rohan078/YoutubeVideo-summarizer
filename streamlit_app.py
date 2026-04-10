"""
YouTube → transcript → article (SummarizationMiddleware for long videos) → optional web page.

Run from this folder:

    set GROQ_API_KEY=gsk_...
    streamlit run streamlit_app.py
"""

from __future__ import annotations

import streamlit as st

from youtube_article_app.pipeline import run_pipeline

st.set_page_config(page_title="YouTube to Article AI Summarizer", layout="wide")

st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(180deg, #0B1022 0%, #050A16 100%);
            color: #EDEDED;
        }
        .block-container {
            padding-top: 2.2rem;
            max-width: 1200px;
        }
        .main-title {
            font-size: 2.2rem;
            font-weight: 700;
            margin-bottom: 1.3rem;
            color: #F8FAFC;
        }
        .stTextInput label {
            color: #E5E7EB !important;
            font-size: 0.88rem !important;
            font-weight: 500 !important;
        }
        .stTextInput > div > div > input {
            background-color: rgba(255, 255, 255, 0.07);
            border: 1px solid rgba(255, 255, 255, 0.15);
            border-radius: 8px;
            color: #FFFFFF;
        }
        .stButton > button {
            border-radius: 6px;
            border: 1px solid rgba(255, 255, 255, 0.25);
            background-color: rgba(255, 255, 255, 0.04);
            color: #F8FAFC;
            padding: 0.45rem 1rem;
            font-weight: 500;
        }
        .stButton > button:hover {
            border-color: rgba(255, 255, 255, 0.5);
            background-color: rgba(255, 255, 255, 0.08);
            color: #FFFFFF;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def main() -> None:
    st.markdown('<div class="main-title">YouTube to Article AI Summarizer</div>', unsafe_allow_html=True)

    url = st.text_input("Enter YouTube URL", placeholder="https://www.youtube.com/watch?v=...")

    with st.expander("Advanced options", expanded=False):
        search_query = st.text_input(
            "Search (optional)",
            placeholder="Keywords to find a video when URL is empty",
        )
        build_html = st.checkbox("Offer HTML download", value=True)
        max_related = st.slider("Max related videos", 2, 10, 5)

    if not st.button("Generate Article"):
        return

    url_clean = (url or "").strip()
    q_clean = (search_query or "").strip()
    if not url_clean and not q_clean:
        st.warning("Enter a YouTube URL or a search query.")
        return

    try:
        with st.spinner("Transcript and article… (can take a minute)"):
            result = run_pipeline(
                youtube_url=url_clean or None,
                search_query=q_clean or None,
                max_related=max_related,
                build_web_page=build_html,
            )
    except Exception as e:
        st.error(str(e))
        return

    article_tab, meta_tab = st.tabs(["Article", "Sources & download"])

    with article_tab:
        st.markdown(result.article_markdown)

    with meta_tab:
        st.markdown(f"[Open primary video]({result.primary_url})")
        if result.related_urls:
            st.markdown("**Related**")
            for u in result.related_urls:
                st.markdown(f"- [{u}]({u})")

        if build_html and result.html_single_file:
            st.download_button(
                "Download article.html",
                result.html_single_file,
                file_name="article.html",
                mime="text/html",
            )
            with st.expander("HTML preview (first 8000 characters)"):
                st.code(result.html_single_file[:8000], language="html")


if __name__ == "__main__":
    main()
