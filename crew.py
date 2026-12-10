"""CrewAI Web Research Assistant - core crew definition.

A single agent ("Web Researcher") with a single task that researches any topic
using the web and returns a structured research brief.

Web search uses a free, keyless DuckDuckGo search tool — no Serper or other
search API key is required. The only credential the user provides is the LLM
API key (OpenAI or Google Gemini), which is resolved at runtime via the UI.
"""

import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
import requests
from bs4 import BeautifulSoup

load_dotenv()


@tool("Web Search")
def web_search(query: str) -> str:
    """Search the web for a query and return titles, snippets, and URLs.

    Uses Bing's public HTML search endpoint — no API key required.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        )
    }
    try:
        response = requests.get(
            "https://www.bing.com/search",
            headers=headers,
            params={"q": query},
            timeout=20,
        )
        response.raise_for_status()
    except Exception as exc:  # noqa: BLE001
        return f"Search request failed: {exc}"

    soup = BeautifulSoup(response.text, "html.parser")
    results = []
    for item in soup.select("li.b_algo")[:5]:
        a = item.select_one("h2 a")
        if not a:
            continue
        title = a.get_text(strip=True)
        url = a.get("href", "")
        # Bing wraps real URLs as base64 in the "u=a1..." query parameter
        import base64
        import re

        match = re.search(r"[?&]u=a1([^&]+)", url)
        if match:
            try:
                padded = match.group(1) + "=" * (-len(match.group(1)) % 4)
                url = base64.urlsafe_b64decode(padded).decode("utf-8")
            except Exception:  # noqa: BLE001
                pass
        snippet = item.select_one(".b_caption p")
        summary = snippet.get_text(strip=True) if snippet else ""
        results.append(f"- {title}\n  URL: {url}\n  Snippet: {summary}")

    return "\n\n".join(results) if results else "No results found."


def _resolve_llm(provider: str, api_key: str | None, model: str | None) -> LLM:
    """Build the LLM for the given provider, resolving the API key."""
    provider = (provider or "openai").strip().lower()

    if provider in ("google", "gemini"):
        key = api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError(
                "No Google/Gemini API key provided. Enter it in the sidebar or set "
                "GOOGLE_API_KEY / GEMINI_API_KEY in your environment."
            )
        model = model or "gemini/gemini-3.8-flash"
        return LLM(model=model, api_key=key, temperature=0.5)

    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError(
            "No OpenAI API key provided. Enter it in the sidebar or set "
            "OPENAI_API_KEY in your environment."
        )
    model = model or "gpt-4o-mini"
    return LLM(model=model, api_key=key, temperature=0.5)


def build_crew(
    api_key: str | None = None,
    provider: str | None = None,
    model: str | None = None,
) -> Crew:
    """Build a crew with the given LLM credentials."""
    provider = (provider or os.getenv("LLM_PROVIDER", "openai")).strip().lower()
    llm = _resolve_llm(provider, api_key, model)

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
        tools=[web_search],
        llm=llm,
        verbose=True,
    )

    research_task = Task(
        description=(
            "Research the topic: {topic}\n\n"
            "1. Use the web search tool to find recent, reliable information about "
            "the topic. Run several searches with different queries to gather "
            "enough material.\n"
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
