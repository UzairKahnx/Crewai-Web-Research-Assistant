"""Streamlit UI for the CrewAI Web Research Assistant.

The user provides only their LLM API key (OpenAI or Google Gemini) in the
sidebar. Web search is keyless (DuckDuckGo), so no search API key is needed.
"""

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
    st.header("🔐 Your API key")
    provider_label = st.selectbox(
        "LLM provider",
        options=["Google Gemini", "OpenAI"],
        index=0,
        help="Choose which LLM provider powers the research agent.",
    )
    provider_key = "google" if provider_label == "Google Gemini" else "openai"
    default_model = (
        "gemini/gemini-2.0-flash" if provider_key == "google" else "gpt-4o-mini"
    )
    api_key = st.text_input(
        f"{provider_label} API key",
        type="password",
        help=(
            "Get a free Gemini key at https://aistudio.google.com/app/apikey"
            if provider_key == "google"
            else "Get an OpenAI key at https://platform.openai.com/api-keys"
        ),
    )
    model = st.text_input(
        "Model (optional)",
        value=default_model,
        help=(
            "Leave as-is, or try another current model such as "
            "gemini/gemini-2.5-flash"
            if provider_key == "google"
            else "Leave as-is or enter another OpenAI model name."
        ),
    )
    st.caption("Only your LLM key is needed — web search is free and keyless.")
    st.divider()
    st.header("How to use")
    st.markdown(
        "1. Paste your API key above.\n"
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
