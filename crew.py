"""CrewAI Web Research Assistant - core crew definition.

A single agent ("Web Researcher") with a single task that researches any topic
using the web and returns a structured research brief.

The LLM provider and API key are resolved at runtime (via function arguments or
environment variables) instead of at import time, so users can supply their own
key through the UI (OpenAI or Google Gemini).
"""

import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool

load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")


def _resolve_llm(provider: str, api_key: str | None, model: str | None) -> LLM:
    """Build the LLM for the given provider, resolving the API key."""
    provider = (provider or "openai").strip().lower()

    if provider in ("google", "gemini"):
        key = api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError(
                "No Google/Gemini API key provided. Enter it in the sidebar or set "
                "GOOGLE_API_KEY / GEMINI_API_KEY in your .env file."
            )
        model = model or "gemini/gemini-1.5-flash"
        return LLM(model=model, api_key=key, temperature=0.5)

    # Default: OpenAI
    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError(
            "No OpenAI API key provided. Enter it in the sidebar or set "
            "OPENAI_API_KEY in your .env file."
        )
    model = model or "gpt-4o-mini"
    return LLM(model=model, api_key=key, temperature=0.5)


def build_crew(
    api_key: str | None = None,
    provider: str | None = None,
    model: str | None = None,
) -> Crew:
    """Build a crew with the given LLM credentials.

    Parameters
    ----------
    api_key:
        LLM API key. Falls back to environment variables when not given.
    provider:
        "openai" (default) or "google"/"gemini".
    model:
        Optional model name. Defaults to gpt-4o-mini or gemini/gemini-1.5-flash.
    """
    provider = (provider or os.getenv("LLM_PROVIDER", "openai")).strip().lower()
    llm = _resolve_llm(provider, api_key, model)

    search_tool = SerperDevTool()

    researcher = Agent(
        role="Web Researcher",
        goal=(
            "Research the given topic thoroughly using web search and produce a "
            "clear, well-structured research brief with accurate, up-to-date "
            "information gathered from the web."
        ),
        backstory=(
            "You are an expert research analyst with years of experience finding, "
            "verifying, and synthesizing information from the web. You know how to "
            "use search tools to locate reliable sources, extract key facts and "
            "data, and present findings in a way that is easy for anyone to "
            "understand."
        ),
        tools=[search_tool],
        llm=llm,
        verbose=True,
    )

    research_task = Task(
        description=(
            "Research the topic: {topic}\n\n"
            "1. Use the web search tool to find recent, reliable information about "
            "the topic.\n"
            "2. Gather key findings, supporting facts/data, and the source URLs.\n"
            "3. Produce a concise research brief in the following markdown format:\n\n"
            "# Title: <topic>\n\n"
            "## Overview\n<short overview of the topic>\n\n"
            "## Key Findings\n- <key finding 1>\n- <key finding 2>\n...\n\n"
            "## Supporting Facts / Data\n- <supporting fact or data point>\n...\n\n"
            "## Sources\n- <source URL 1>\n- <source URL 2>\n...\n\n"
            "## Conclusion\n<brief conclusion>\n"
        ),
        expected_output=(
            "A well-formatted markdown research brief containing a title, short "
            "overview, bullet-point key findings, supporting facts or data, source "
            "URLs, and a brief conclusion."
        ),
        agent=researcher,
    )

    return Crew(
        agents=[researcher],
        tasks=[research_task],
        process=Process.sequential,
        verbose=True,
    )


def run_research(
    topic: str,
    api_key: str | None = None,
    provider: str | None = None,
    model: str | None = None,
) -> str:
    """Run the research crew for a given topic and return the research brief."""
    crew = build_crew(api_key=api_key, provider=provider, model=model)
    result = crew.kickoff(inputs={"topic": topic})
    return str(result)
