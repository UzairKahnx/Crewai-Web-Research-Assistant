# CrewAI Web Research Assistant

A small CrewAI application that takes any research topic from a user and returns a clear, well-structured research brief based on information gathered from the web. Includes a friendly Streamlit user interface.

## Features

- **One agent, one task**: A single `Web Researcher` agent with a single research task.
- **Web search**: Uses `SerperDevTool` to fetch live information from the web.
- **User input**: Accepts the research topic at runtime (`crew.kickoff(inputs={"topic": "..."})`).
- **Structured output**: Title, short overview, key findings, supporting facts/data, source URLs, and a conclusion.
- **Streamlit UI**: Simple, user-friendly web interface.

## Project structure

```
crew.py          # CrewAI agent, task, and crew definition
app.py           # Streamlit user interface
requirements.txt # Python dependencies
.env.example     # Example environment variables (copy to .env)
README.md        # This file
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/UzairKahnx/Crewai-Web-Research-Assistant.git
cd Crewai-Web-Research-Assistant
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# or
source .venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

### 3. Configure API keys

Copy `.env.example` to `.env` and fill in your keys:

```bash
copy .env.example .env        # Windows
# or
cp .env.example .env          # Mac/Linux
```

Edit `.env`:

```text
OPENAI_API_KEY=sk-your-openai-api-key
SERPER_API_KEY=your-serper-api-key
```

You need:
- An [OpenAI API key](https://platform.openai.com/api-keys) (powers the agent's LLM).
- A [Serper API key](https://serper.dev/) (powers the `SerperDevTool` web search).

### 4. Run the app

```bash
streamlit run app.py
```

Then open the URL Streamlit prints (usually `http://localhost:8501`), enter a topic, and click **Start Research**.

## How it works

- `crew.py` defines the `Web Researcher` agent (role, goal, backstory, LLM) with a single task that produces a markdown research brief for `{topic}`. Web search uses a free, **keyless** tool (Bing HTML via `requests` + `BeautifulSoup`) — no Serper or other search API key is needed. The LLM key is resolved at runtime via the sidebar, never at import time, so the app never crashes on startup.
- `app.py` is a Streamlit UI with a sidebar where the user provides **only one API key** (OpenAI or Google Gemini), enters a research topic, and clicks **Start Research**. It runs `crew.kickoff(inputs={"topic": topic})` and displays the resulting brief.

## Running for the first time (no `.env` needed)

1. `pip install -r requirements.txt`
2. `streamlit run app.py`
3. In the sidebar, paste your LLM API key (Google Gemini by default), enter a topic, and click **Start Research**.

Get a free Gemini key at https://aistudio.google.com/app/apikey. The default model is `gemini/gemini-2.0-flash`; you can change it in the sidebar if needed.

No search API key and no `.env` file are required.

## License

MIT
