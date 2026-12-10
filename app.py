"""Streamlit user interface for the CrewAI Web Research Assistant.

New users can provide every API key through the sidebar — no `.env` editing is
required. Enter your LLM key (OpenAI or Google Gemini) and your Serper search key,
then enter a research topic to receive a structured research brief.
"""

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
    "built from live web information. All API keys are entered below and are not "
    "stored anywhere."
)

with st.sidebar:
    st.header("🔐 API credentials (enter your own)")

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

    llm_key = st.text_input(
        f"{provider_label} API key",
        type="password",
        help=f"Get a key from {'Google AI Studio' if provider_key == 'google' else 'OpenAI Platform'}.",
    )

    serper_key = st.text_input(
        "Serper API key (web search)",
        type="password",
        help="Get a free key from https://serper.dev/. Required for live web search.",
    )

    st.divider()
    st.header("How to use")
    st.markdown(
        "1. Paste your LLM API key and Serper API key above.\n"
        "2. Enter a research topic.\n"
        "3. Click **Start Research**."
    )
    st.caption("Tip: you can also set these in a `.env` file instead of the sidebar.")

topic = st.text_input("Research topic", placeholder="e.g. Renewable energy trends in 2026")
run_btn = st.button("Start Research", type="primary", use_container_width=True)

if run_btn:
    if not topic or not topic.strip():
        st.warning("Please enter a research topic.")
    elif not llm_key:
        st.error(f"Please enter your {provider_label} API key in the sidebar.")
    elif not serper_key:
        st.error("Please enter your Serper API key in the sidebar (required for web search).")
    else:
        with st.spinner("Researching the web... this may take a minute."):
            try:
                brief = run_research(
                    topic.strip(),
                    api_key=llm_key,
                    provider=provider_key,
                    model=model.strip() or None,
                    serper_api_key=serper_key.strip(),
                )
                st.success("Research complete!")
                st.markdown("---")
                st.markdown(brief)
            except Exception as exc:  # noqa: BLE001 - show friendly UI error
                st.error(f"Research failed: {exc}")
