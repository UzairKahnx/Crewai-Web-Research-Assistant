"""CrewAI Web Research Assistant - core crew definition.

A single agent ("Web Researcher") with a single task that researches any topic
using the web and returns a structured research brief.
"""

import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY is not set. Copy .env.example to .env and add your keys."
    )

# Configure the LLM for the agent
llm = LLM(
    model="gpt-4o-mini",
    api_key=OPENAI_API_KEY,
    temperature=0.5,
)

# Web search tool (reads SERPER_API_KEY from the environment automatically)
search_tool = SerperDevTool()


def build_crew():
    """Build and return the CrewAI crew with one agent and one task."""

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

    crew = Crew(
        agents=[researcher],
        tasks=[research_task],
        process=Process.sequential,
        verbose=True,
    )

    return crew


# Module-level crew instance reused by the UI
research_crew = build_crew()


def run_research(topic: str) -> str:
    """Run the research crew for a given topic and return the research brief."""
    result = research_crew.kickoff(inputs={"topic": topic})
    return str(result)
