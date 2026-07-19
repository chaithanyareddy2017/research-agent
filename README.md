# arXiv Agentic Research Summarizer

An autonomous research agent that fetches papers from arXiv, drafts a summary, critiques it, and revises — all powered by Llama 3.3 70B via Groq.

## Architecture

arXiv API → XML Parse → Clean → Draft → Critique → Revise → Web UI

### Agentic Loop
This project uses a 3-call LLM pipeline — not a single prompt:

1. **Draft** — LLM reads cleaned abstracts and writes a first summary
2. **Critique** — A separate LLM-as-judge prompt reviews the draft against the source using an explicit rubric (unsupported claims, missing findings, vague language, omitted specifics)
3. **Revise** — LLM fixes every issue flagged in the critique

This pattern mirrors production research agents and RAG pipelines used in industry.

## Tech Stack

| Layer | Tool |
|---|---|
| Paper Fetching | arXiv REST API |
| XML Parsing | Python ElementTree |
| Text Cleaning | regex + html module |
| LLM | Llama 3.3 70B via Groq |
| Backend | Flask |
| Frontend | Jinja2 + Tailwind CSS |
| Download | Flask session + Response |

## Setup

```bash
git clone https://github.com/yourusername/arxiv-summarizer
cd arxiv-summarizer
pip install -r requirements.txt
```

Create `.env`:

Run:
```bash
python api.py
```

Open `http://localhost:5000`

## How It Works

1. User enters a research topic
2. Script queries arXiv API and fetches N papers
3. XML response is parsed and cleaned
4. Three sequential LLM calls produce the final report
5. Results render as an inline document with download option

## Screenshots

> Add screenshots here after deployment

## Author

Built by Chaithanya Reddy