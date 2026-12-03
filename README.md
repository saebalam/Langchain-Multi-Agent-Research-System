# Multi-Agent Research System

A small open-source research assistant that turns a topic into a structured, web-informed report. It uses a team of LangChain-powered agents and chains to search for sources, read a selected page, draft a report, and review the draft.

The project includes a Streamlit interface for interactive use and a simple Python entry point for running a sample topic from the command line.

## Features

- Search the web for recent material with Tavily.
- Select a relevant result and extract readable page content using layered HTML extraction.
- Generate a structured report with Google Gemini.
- Ask a separate critic chain to score the report and identify strengths and gaps.
- View search notes, extracted content, the report, and the critique in a Streamlit UI.
- Download the report as Markdown.

## Architecture

```text
Research topic
     |
     v
Search agent (Gemini + Tavily tool)
     |  search results
     v
Reader agent (Gemini + scrape_url tool)
     |  extracted source content
     v
Writer chain (Gemini)
     |  structured research report
     v
Critic chain (Gemini)
     |
     v
Report + review + research notes
```

The stages run sequentially in `run_research_pipeline()`:

1. **Search** — The search agent calls Tavily and returns up to five results.
2. **Read** — The reader agent chooses a relevant URL and calls the scraper. Extraction tries Trafilatura first, then Readability and BeautifulSoup, with a final plain-text fallback.
3. **Write** — A prompt chain combines the search results and extracted text into an introduction, key findings, conclusion, and sources section.
4. **Critique** — A second prompt chain reviews the report and returns a score, strengths, areas to improve, and a verdict.

The critic currently provides feedback only; it does not revise the report or trigger another research pass.

## Tech stack

- **Python** — application and pipeline code
- **LangChain** and **langchain-google-genai** — agents, prompts, and model calls
- **Google Gemini** — language model used by the agents and chains
- **Tavily** — web search API
- **Requests**, **Trafilatura**, **Readability**, and **BeautifulSoup** — fetching and extracting web page text
- **Streamlit** — interactive web interface
- **python-dotenv** — local environment variable loading

## Requirements

- Python 3.10 or newer (recommended)
- A Google Gemini API key
- A Tavily API key
- Internet access for model calls, web search, and page fetching

## Getting started

### 1. Clone the repository

```bash
git clone <repository-url>
cd Langchain-Multi-Agent-Research-System
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure API keys

For the Streamlit app, enter both keys in the sidebar when the app opens. Alternatively, set them as environment variables before starting the app:

```text
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
```

You can also put these variables in a local `.env` file in the project root. Keep the file private; `.env` files are ignored by Git. Never commit API keys. Streamlit secrets can also be used for deployment via `.streamlit/secrets.toml`:

```toml
GOOGLE_API_KEY = "your_google_api_key"
TAVILY_API_KEY = "your_tavily_api_key"
```

### 5. Start the app

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, enter a research topic, and select **Start research**. The run may take a few minutes and uses the configured third-party APIs.

## Command-line example

`main.py` runs the pipeline directly with a topic currently set in the file:

```bash
python main.py
```

Edit the `topic` value in `main.py` to change the query. This path expects `GOOGLE_API_KEY` and `TAVILY_API_KEY` to be available in the process environment (or in a root `.env` file).

## Repository layout

```text
.
├── app.py                  # Streamlit user interface
├── main.py                 # Command-line sample entry point
├── requirements.txt        # Python dependencies
├── LICENSE                 # Apache License 2.0
└── src/
    ├── agents/
    │   └── agents.py       # Search/reader agents and writer/critic chains
    ├── pipeline/
    │   └── pipeline.py     # Four-stage research orchestration
    └── tools/
        └── tools.py        # Tavily search and web page scraping tools
```

## Configuration and behavior

- The Gemini model is configured in `src/agents/agents.py`.
- Tavily is currently configured to return at most five search results.
- Extracted page text is capped to keep the model input bounded.
- The pipeline prints intermediate results to standard output, which is useful when running from a terminal and may appear in deployment logs.
- Search quality, extraction success, latency, and API costs depend on the external services and the pages returned for a topic.

## Limitations

- The system reads one selected page in depth; it does not independently verify claims across multiple full-text sources.
- Web scraping can fail on sites that block automated requests or render their content in the browser.
- The report and critique are model-generated and can contain omissions or inaccuracies. Check the cited sources before relying on the output.
- API usage may incur charges or be subject to provider rate limits.

## Contributing

Contributions are welcome. Open an issue to discuss a bug or feature, then submit a pull request with a focused change and a clear description. Please do not include API keys, private `.env` files, or other credentials in commits.

## License

This project is distributed under the Apache License 2.0. See [LICENSE](LICENSE).
