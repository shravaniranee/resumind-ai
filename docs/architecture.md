# Resumind AI — Architecture

Resumind AI is a **Mini AI Resume Analyzer**. A user uploads a resume (PDF,
DOCX, or TXT); the app extracts and normalizes the text, runs deterministic
and AI-powered analysis, and renders an ATS-style intelligence dashboard.

The repository is organized as a **monorepo** (frontend + supporting services
in one repo) with a **modular architecture** (each responsibility lives in its
own package).

## Layout

```
resumind-ai/
├── app.py                 # Thin entry point — `streamlit run app.py`
│
├── apps/                  # Deployable applications (the "frontend")
│   └── streamlit/
│       ├── main.py        # Page setup + state machine (routing)
│       ├── components/    # One module per view / UI region
│       │   ├── sidebar.py
│       │   ├── navbar.py
│       │   ├── hero_upload.py
│       │   ├── processing.py
│       │   └── results.py
│       ├── utils/
│       │   └── html.py    # render_html / local_css helpers
│       └── styles/
│           └── styles.css
│
├── services/              # Application logic ("backend" services)
│   ├── extraction/
│   │   └── parser.py      # file -> normalized resume text
│   └── analysis/
│       ├── analyzer.py    # orchestrates heuristics + AI, shapes final result
│       ├── gemini_analyzer.py  # Gemini scoring & feedback
│       └── heuristics.py  # deterministic skill / experience detection
│
├── core/                  # Shared, cross-cutting configuration
│   └── config.py          # model name, prompt template, response schema
│
├── tests/                 # Test suite (mirrors the services layout)
│   ├── extraction/
│   │   └── test_parser.py
│   └── fixtures/
│       └── john_doe_resume.pdf
│
└── docs/
    └── architecture.md
```

## Data flow

```
                        app.py  (load_dotenv, launch)
                           │
                           ▼
                  apps/streamlit/main.py
                     (state machine)
                           │
        welcome ──► upload ──► analyzing ──► results
                                  │
                                  ▼
                services/extraction/parser.py
                (extract_resume_text: file → text)
                                  │
                                  ▼
                 services/analysis/analyzer.py
                        (analyze_resume)
                       ┌──────────┴───────────┐
                       ▼                      ▼
                 heuristics.py         gemini_analyzer.py
             (skills, experience)     (scores, summary,
                                       strengths, weaknesses,
                                       suggestions)
                                  │
                                  ▼
                     core/config.py  (prompt + schema)
```

The UI never talks to Gemini directly. It calls two service entry points —
`extract_resume_text(...)` and `analyze_resume(...)` — and everything else is
an internal detail of the `services` layer. That separation is what lets the
extraction, analysis, and UI work proceed independently.

## Module ownership (team mapping)

| Assignment module                              | Lives in                          |
| ---------------------------------------------- | --------------------------------- |
| Member 1 — Streamlit UI & UX                   | `apps/streamlit/**`               |
| Member 2 — Resume Upload & Text Extraction     | `services/extraction/**`          |
| Member 3 — AI Analysis                         | `services/analysis/**`, `core/`   |
| Member 4 — GitHub, Testing, Docs & Integration | `app.py`, `tests/`, `docs/`, root |

## Key design decisions

- **`services/` rather than `backend/`.** There is no separate server process;
  the analysis logic runs in-process. Calling it `backend/` would wrongly imply
  a standalone API. If a FastAPI service is added later, it would go under
  `apps/api/` and become the real backend.
- **Thin root `app.py`.** Running `streamlit run app.py` puts the repo root on
  `sys.path`, so the `apps`, `services`, and `core` packages import cleanly with
  no path hacks. `load_dotenv()` runs here first, because the extraction layer
  reads `GEMINI_API_KEY` at import time.
- **One config in `core/`.** The previous duplicate config module was removed;
  `core/config.py` is the single source of the model name, prompt, and schema.
- **Tests mirror `services/`.** Test import paths and mocks target the real
  module locations (e.g. `services.extraction.parser.genai.Client`).
