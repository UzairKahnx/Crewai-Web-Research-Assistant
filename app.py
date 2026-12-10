"""Streamlit user interface for the CrewAI Web Research Assistant."""

import os
import streamlit as st
from dotenv import load_dotenv

from crew import run_research

load_dotenv()

st.set_page_config(
    page_title="CrewAI Web Research Assistant",
    page_icon="🔍",
    layout="wide",
)

st.title("🔍 CrewAI Web Research Assistant")
st.markdown(
    "Enter any research topic and receive a clear, well-structured research brief "
    "built from live web information."
)

with st.sidebar:
    st.header("How to use")
    st.markdown(
        "1. Add your API keys to a `.env` file (copy from `.env.example`).\n"
        "2. Enter a research topic below.\n"
        "3. Click **Start Research**.\n\n"
        "**Required keys:**\n"
        "- `OPENAI_API_KEY` — powers the research agent\n"
        "- `SERPER_API_KEY` — powers the web search tool"
    )
    st.divider()
    st.caption("Built with CrewAI + Streamlit")

topic = st.text_input("Research topic", placeholder="e.g. Renewable energy trends in 2026")
run_btn = st.button("Start Research", type="primary", use_container_width=True)

if run_btn:
    if not topic or not topic.strip():
        st.warning("Please enter a research topic.")
    elif not os.getenv("OPENAI_API_KEY"):
        st.error(
            "OPENAI_API_KEY is not set. Please add it to your `.env` file and restart the app."
        )
    elif not os.getenv("SERPER_API_KEY"):
        st.error(
            "SERPER_API_KEY is not set. Please add it to your `.env` file and restart the app."
        )
    else:
        with st.spinner("Researching the web... this may take a minute."):
            try:
                brief = run_research(topic.strip())
                st.success("Research complete!")
                st.markdown("---")
                st.markdown(brief)
            except Exception as exc:  # noqa: BLE001 - show friendly UI error
                st.error(f"Research failed: {exc}")
