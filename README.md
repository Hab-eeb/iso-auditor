# ISO 27002 Policy Auditor API

A FastAPI backend for uploading policy PDFs, extracting text, inferring relevant ISO/IEC 27002:2022 scope, and generating clause-led control coverage assessments with AI.

## Overview

This project is an MVP backend for a hackathon compliance product. It is designed to:

- Accept a policy PDF upload.
- Extract readable text from the document.
- Infer the most relevant ISO 27002 themes, clauses, and control IDs.
- Select audit scope using a clause-led approach.
- Assess selected controls against the full policy text.
- Return a structured JSON response with findings, remediation suggestions, and a summary score.

The current LLM strategy is:

- **Primary model:** Gemini (`gemini-3.1-flash-lite` or your configured Gemini model)
- **Fallback model:** DeepSeek via OpenAI-compatible API
- **Retry logic:** Retry Gemini up to 3 times before falling back to DeepSeek

## Current Flow

1. User uploads a PDF to the `/audit` endpoint.
2. The backend extracts text using `pypdf`.
3. The backend either:
   - uses manually selected themes, or
   - infers scope from the document using the LLM.
4. For inferred scope, the backend uses **clause-led selection**:
   - all controls in predicted clauses
   - plus any explicitly predicted control IDs
5. The selected controls are assessed against the **full extracted document text**.
6. The API returns:
   - extracted text preview
   - inferred/manual scope
   - selected controls
   - control-by-control assessments
   - audit summary

## Tech Stack

- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic
- pypdf
- Google Gemini API
- DeepSeek API (fallback)

## Project Structure

```bash
.
├── app/
│   ├── api/
│   │   └── audit.py
│   ├── services/
│   │   ├── audit_service.py
│   │   ├── controls_loader.py
│   │   ├── llm_service.py
│   │   ├── pdf_service.py
│   │   └── scope_service.py
│   ├── config.py
│   ├── main.py
│   └── schemas.py
├── data/
│   └── controls.json
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create `.env`

Create a local `.env` file using `.env.example` as a template.

Example:

```env
GEMINI_API_KEY=your_gemini_key_here
GEMINI_MODEL=gemini-3.1-flash-lite

DEEPSEEK_API_KEY=your_deepseek_key_here
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com

LLM_MAX_RETRIES=3
```

## Run Locally

```bash
uvicorn app.main:app --reload
```

App URLs:

- API root: `http://127.0.0.1:8000`
- Swagger docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## API Endpoints

### `GET /health`

Returns service health and number of loaded controls.

### `POST /audit`

Accepts:

- `file`: PDF file upload
- `selected_themes` (optional, repeatable): one or more of:
  - `organizational`
  - `people`
  - `physical`
  - `technological`

If `selected_themes` is not provided, the backend infers scope automatically.

## Example Requests

### Automatic scope inference

```bash
curl -X POST "http://127.0.0.1:8000/audit" \
  -F "file=@/full/path/to/sample-policy.pdf"
```

### Manual multi-theme selection

```bash
curl -X POST "http://127.0.0.1:8000/audit" \
  -F "file=@/full/path/to/sample-policy.pdf" \
  -F "selected_themes=organizational" \
  -F "selected_themes=technological"
```

## Example Response Shape

```json
{
  "filename": "sample-policy.pdf",
  "content_type": "application/pdf",
  "size_bytes": 245881,
  "page_count": 12,
  "extracted_characters": 18433,
  "preview": "Information Security Policy ...",
  "selected_themes": ["organizational", "technological"],
  "scope": {
    "predicted_themes": ["organizational", "technological"],
    "predicted_clauses": [5, 8],
    "predicted_control_ids": ["5.1", "5.10", "8.12"],
    "rationale": "This document discusses governance responsibilities and technical safeguards."
  },
  "selected_controls_count": 8,
  "selected_controls": [],
  "assessments": [],
  "summary": {
    "total_controls": 8,
    "covered": 3,
    "partial": 2,
    "missing": 3,
    "compliance_score": 50.0
  },
  "message": "PDF uploaded, scope determined, and control assessments completed successfully."
}
```

## Scoring Logic

Current scoring is document-coverage based:

- `covered` = 1.0
- `partial` = 0.5
- `missing` = 0.0

Formula:

```text
((covered * 1.0) + (partial * 0.5)) / total_controls * 100
```

This score reflects **policy coverage**, not full ISO certification readiness.

## Notes on Scope Selection

### Manual selection

If the user sends `selected_themes`, the backend assesses **all controls in those themes**.

### Inferred selection

If no themes are manually supplied, the backend infers:

- predicted themes
- predicted clauses
- predicted control IDs

The final audit scope is **clause-led**:

- all controls in predicted clauses
- plus any explicitly predicted control IDs

This prevents under-scoping the audit to only a few model-picked controls.

## Known Limitations

- `pypdf` works best for text-based PDFs, not scanned image PDFs.
- Full-document assessment may become expensive or hit token limits on very large files.
- If very large documents create model issues, the next step is chunking and result merging.
- This MVP assesses document coverage only, not operational effectiveness or evidence maturity.

## Roadmap

- Phase 6: frontend-friendly response shaping
- Dashboard/UI integration in Replit
- Exportable compliance scorecards
- Chunked audits for large policies
- OCR fallback for scanned PDFs
- Additional frameworks beyond ISO 27002

## Git Hygiene

Recommended `.gitignore` entries:

```gitignore
.venv/
__pycache__/
*.pyc
.env
.DS_Store
```

Recommended `.env.example`:

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.1-flash-lite
DEEPSEEK_API_KEY=
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
LLM_MAX_RETRIES=3
```

## Replit Deployment Plan

Recommended flow:

1. Push this repo to GitHub.
2. Import the GitHub repo into Replit.
3. Add environment variables in Replit Secrets.
4. Run the backend with:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

5. Share the deployed backend URL with the frontend teammate.

## License

Add your preferred license before publishing publicly.
