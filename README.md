# AI Resume Analyzer

Production-oriented Streamlit application for evidence-based resume analysis
using OpenAI GPT.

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
only after the user submits the form and grants processing consent. Model
responses are schema-validated and displayed as advisory career guidance, not
as a hiring decision.