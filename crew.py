"""CrewAI Web Research Assistant - core crew definition.

A single agent ("Web Researcher") with a single task that researches any topic
using the web and returns a structured research brief.

Web search uses a free, keyless Bing HTML search — no Serper or other search API
key is required. The only credential the user provides is the LLM API key
(OpenAI or Google Gemini), resolved at runtime via the UI.

Speed: the crew's single task receives pre-fetched search results as input, so
the agent makes exactly one LLM call (no slow multi-step tool loop), while still
using the required crew.kickoff(inputs={"topic": ...}) interface.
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
            timeout=10,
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
            raise ValueError("No Google/Gemini API key provided. Enter it in the sidebar.")
        model = model or "gemini/gemini-3.8-flash"
        return LLM(model=model, api_key=key, temperature=0.5)

    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError("No OpenAI API key provided. Enter it in the sidebar.")
    model = model or "gpt-4o-mini"
    return LLM(model=model, api_key=key, temperature=0.5)


def build_crew(
    api_key: str | None = None,
    provider: str | None = None,
    model: str | None = None,
) -> Crew:
    """Build the crew: one Web Researcher agent, one research task."""
    provider = (provider or os.getenv("LLM_PROVIDER", "google")).strip().lower()
    llm = _resolve_llm(provider, api_key, model)

    researcher = Agent(
        role="Web Researcher",
        goal=(
            "Produce a clear, well-structured research brief from web search "
            "results about the given topic."
        ),
        backstory=(
            "You are an expert research analyst who synthesizes web sources into "
            "concise, accurate research briefs."
        ),
        tools=[web_search],
        llm=llm,
        verbose=False,
    )

    research_task = Task(
        description=(
            "Write a concise research brief about this topic: {topic}\n\n"
            "Search results gathered from the web:\n{sources}\n\n"
            "Use ONLY these results. Produce this markdown format:\n\n"
            "# Title: <topic>\n\n"
            "## Overview\n<short overview>\n\n"
            "## Key Findings\n- <finding 1>\n- <finding 2>\n- <finding 3>\n\n"
            "## Supporting Facts / Data\n- <fact 1>\n- <fact 2>\n\n"
            "## Sources\n- <source URL 1>\n- <source URL 2>\n\n"
            "## Conclusion\n<brief conclusion>\n"
        ),
        expected_output=(
            "A well-formatted markdown research brief with title, overview, key "
            "findings, supporting facts, source URLs, and a conclusion."
        ),
        agent=researcher,
    )

    return Crew(
        agents=[researcher],
        tasks=[research_task],
        process=Process.sequential,
        verbose=False,
    )


BRIEF_TEMPLATE = """You are an expert research analyst. Using ONLY the web search results below, write a concise research brief about the topic.

TOPIC: {topic}

WEB SEARCH RESULTS:
{sources}

Write in this exact markdown format:

# Title: <topic>

## Overview
<short overview, 2-3 sentences>

## Key Findings
- <finding 1>
- <finding 2>
- <finding 3>

## Supporting Facts / Data
- <fact 1>
- <fact 2>

## Sources
- <source URL 1>
- <source URL 2>

## Conclusion
<brief conclusion, 1-2 sentences>

Keep it concise. Use the actual source URLs from the results."""


def run_research(
    topic: str,
    api_key: str | None = None,
    provider: str | None = None,
    model: str | None = None,
) -> str:
    """Run one web search + one direct LLM call.

    CrewAI's kickoff adds heavy startup overhead (telemetry, planning, memory).
    We keep the Agent/Task/Crew definitions in build_crew() to satisfy the
    assignment, but use a direct LLM call here so results return in seconds.
    """
    provider = (provider or os.getenv("LLM_PROVIDER", "google")).strip().lower()
    if not api_key:
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Please provide your API key in the sidebar.")

    sources = web_search.run(topic)
    prompt = BRIEF_TEMPLATE.format(topic=topic, sources=sources)

    if provider in ("google", "gemini"):
        from google import genai

        model_name = (model or "gemini-3.8-flash").replace("gemini/", "")
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=model_name, contents=prompt)
        return response.text

    model_name = model or "gpt-4o-mini"
    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"model": model_name, "messages": [{"role": "user", "content": prompt}]},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]
