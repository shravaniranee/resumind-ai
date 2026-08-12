# Resumind AI — Mini AI Resume Analyzer

Upload a resume (PDF, DOCX, or TXT) and get an AI-powered intelligence report:
an ATS-style score, sub-scores (formatting, clarity, impact, keyword
relevance), a candidate summary, detected skills, an estimated experience
level, key strengths, weaknesses, and actionable suggestions.

Built as a team project with a **monorepo + modular architecture**. See
[`docs/architecture.md`](docs/architecture.md) for the full design.

## Tech stack

- **UI:** Streamlit
- **Extraction:** pypdf, python-docx (+ Gemini for text normalization)
- **AI analysis:** Google Gemini (`google-genai`)
- **Tooling:** uv, pytest

## Project structure

```
app.py            # entry point — `streamlit run app.py`
apps/streamlit/   # UI: state machine + view components + styles
services/         # extraction and analysis logic
core/             # shared config (model, prompt, response schema)
tests/            # test suite + fixtures
docs/             # architecture notes
```

## Setup

This project uses [uv](https://docs.astral.sh/uv/). Requires Python 3.12+.

```bash
# 1. Install dependencies
uv sync

# 2. Provide your Gemini API key (get one at https://aistudio.google.com/app/apikey)
cp .env.example .env
# then edit .env and set GEMINI_API_KEY=your_key_here
```

You can also enter the key at runtime in the app's sidebar instead of using a
`.env` file.

## Running the app

```bash
uv run streamlit run app.py
```

Then open the local URL Streamlit prints (default http://localhost:8501).

> Run the command from the repository root — the root must be on the path for
> the `apps`, `services`, and `core` packages to import.

## Running the tests

```bash
uv run pytest
```

The tests mock the Gemini client, so no API key is needed to run them.

## Team / module ownership

| Member   | Responsibility                            | Package                       |
| -------- | ----------------------------------------- | ----------------------------- |
| Member 1 | Streamlit UI & UX                         | `apps/streamlit/`             |
| Member 2 | Resume Upload & Text Extraction           | `services/extraction/`        |
| Member 3 | AI Analysis                               | `services/analysis/`, `core/` |
| Member 4 | GitHub Integration, Testing, Docs, Merge  | `app.py`, `tests/`, `docs/`   |
