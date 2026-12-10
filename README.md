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

- `crew.py` defines the `Web Researcher` agent (role, goal, backstory, LLM), equips it with `SerperDevTool`, and defines a single task that produces a markdown research brief for `{topic}`. The LLM provider and API key are resolved at runtime (via the sidebar or environment variables) instead of at import time.
- `app.py` is a Streamlit UI with a sidebar where you choose your LLM provider (**OpenAI** or **Google Gemini**), paste your own API key, enter a research topic, and click **Start Research**. It runs `crew.kickoff(inputs={"topic": topic})` and displays the resulting brief.

## License

MIT
