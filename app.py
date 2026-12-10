"""Streamlit user interface for the CrewAI Web Research Assistant.

Users can pick their LLM provider (OpenAI or Google Gemini), paste their own API
key in the sidebar, enter a research topic, and receive a structured research
brief built from live web information.
"""

import os
import streamlit as st
from dotenv import load_dotenv

from crew import run_research, SERPER_API_KEY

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
    st.header("🔐 API credentials")
    provider_label = st.selectbox(
        "LLM provider",
        options=["OpenAI", "Google Gemini"],
        index=0,
        help="Choose which LLM provider powers the research agent.",
    )
    provider_key = "google" if provider_label == "Google Gemini" else "openai"
    default_model = (
        "gemini/gemini-1.5-flash" if provider_key == "google" else "gpt-4o-mini"
    )
    model = st.text_input(
        "Model (optional)",
        value=default_model,
        help="Leave as-is or override with a specific model name.",
    )
    api_key = st.text_input(
        f"{provider_label} API key",
        type="password",
        help=f"Enter your {provider_label} API key. It is not stored anywhere.",
    )
    st.divider()
    st.caption("Web search still requires SERPER_API_KEY in .env")

    st.header("How to use")
    st.markdown(
        "1. Choose your LLM provider and paste your API key.\n"
        "2. Enter a research topic.\n"
        "3. Click **Start Research**."
    )

topic = st.text_input("Research topic", placeholder="e.g. Renewable energy trends in 2026")
run_btn = st.button("Start Research", type="primary", use_container_width=True)

if run_btn:
    if not topic or not topic.strip():
        st.warning("Please enter a research topic.")
    elif not api_key:
        st.error(f"Please enter your {provider_label} API key in the sidebar.")
    elif not SERPER_API_KEY:
        st.error(
            "SERPER_API_KEY is not set on the server. The web search tool cannot run "
            "without it. Add it to your .env file and restart the app."
        )
    else:
        with st.spinner("Researching the web... this may take a minute."):
            try:
                brief = run_research(
                    topic.strip(),
                    api_key=api_key,
                    provider=provider_key,
                    model=model.strip() or None,
                )
                st.success("Research complete!")
                st.markdown("---")
                st.markdown(brief)
            except Exception as exc:  # noqa: BLE001 - show friendly UI error
                st.error(f"Research failed: {exc}")
