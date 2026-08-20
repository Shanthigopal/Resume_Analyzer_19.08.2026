# AI Resume Analyzer

Streamlit application for evidence-based resume analysis using OpenAI GPT.
The current runtime supports consented pasted-text analysis; document upload,
persistence, sharing, and background jobs remain extension points in the
architecture.

## Features

- Paste resume text and submit it with explicit consent.
- Generate a resume summary, technical skills, soft skills, and experience assessment.
- Receive explainable job recommendations and missing skills.
- Get learning suggestions and prioritized resume improvements.
- Validate all provider output through strict Pydantic schemas.
- Keep secrets in `.env`; no API keys are hardcoded.

## Setup

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[test,dev]"
Copy-Item .env.example .env
```

Set `OPENAI_API_KEY` in `.env`. The application will start without a key, but
analysis remains unavailable until the key is configured.

Run commands from `Resume_Analyzer_19.08.2026`, or install the project with
`pip install -e .`. Configuration discovery also supports a workspace-level
`.env` when the project is nested in another directory.

## Run

```powershell
streamlit run app.py
```

## Validate

```powershell
python -m pytest
python -m compileall -q app.py src tests
```

The application sends pasted resume text to the configured OpenAI provider
only after the user submits the form and grants processing consent. Provider
responses are schema-validated and evidence excerpts are checked against the
submitted text. Model responses are displayed as advisory career guidance,
not as a hiring decision. Never commit `.env` or expose an API key in logs,
examples, screenshots, or issue reports.