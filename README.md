
# AI Tech Consultant — Task 1: Knowledge Brain

## What it does

The Knowledge Brain is a Python service built around the Brilliant Directories Solution Center. It collects help-center articles, splits their content into searchable chunks, stores embeddings in ChromaDB, and exposes search and question-answering endpoints through FastAPI. Answers can include article source information. When the available evidence is insufficient, the API returns an unanswered state and creates a human-escalation ticket.

## Current implementation

- Sitemap-based article discovery and incremental crawling.
- Article content extraction and chunk creation.
- ChromaDB vector storage using the `all-MiniLM-L6-v2` embedding model.
- FastAPI endpoints for health, search, asking questions, and escalation management.
- Basic OCR processing for a sample of 10 images; this is not yet full visual understanding of every screenshot.
- Daily refresh script and a Windows Task Scheduler entry configured for 8:00 AM.
- Twenty evaluation cases have been drafted. Seven API smoke checks have been manually exercised; the full 20-case evaluation is not yet complete.

## Requirements

- Windows 10/11
- Python 3.13 (the development environment used Python 3.13.13)
- VS Code
- Tesseract OCR installed for the image OCR step, if that step is run

## Run locally

Open PowerShell in the repository and activate the existing virtual environment:

```powershell
.\.venv313\Scripts\Activate.ps1
cd task1-knowledge-brain
```

Start the API:

```powershell
python -m uvicorn app.main:app --reload
```

Open the interactive API documentation:

- http://127.0.0.1:8000/docs

Health check:

- http://127.0.0.1:8000/health

Keep the terminal running while using the API. Stop the server with `Ctrl+C`.

## Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Service welcome/status |
| GET | `/health` | Health check |
| POST | `/search` | Retrieve relevant knowledge chunks |
| POST | `/ask` | Ask a question and return an answer with source data |
| POST | `/escalations` | Create an escalation ticket |
| GET | `/escalations` | List escalation tickets; optional `status=pending` or `status=resolved` |
| POST | `/escalations/{ticket_id}/resolve` | Resolve a ticket with an expert response |

Example request for `/ask`:

```json
{
  "question": "How can I create and manage mailboxes?",
  "number_of_results": 3
}
```

## Refresh knowledge

From `task1-knowledge-brain`, run:

```powershell
python daily_refresh.py
```

The refresh script runs the ingestion pipeline. The Windows Task Scheduler entry is configured to run it daily at 8:00 AM. Confirm the task's Last Run Result in Task Scheduler before relying on unattended refreshes.

## Evaluation

The 20 draft test cases are in `evaluation/task1_test_cases.json`. Manual API checks have verified health, search, an answerable question, an unknown question, listing escalations, creating an escalation, and resolving an escalation. See `EVALS.md` for the evidence and remaining tests.

## Known limitations

- Only 10 images have been processed through OCR so far. The assignment's full image-understanding requirement is not yet met.
- Claude is not connected. No Claude model comparison, external LLM cost measurement, or Claude quality evaluation has been completed.
- The 20-case evaluation suite has not yet been fully executed.
- Expert ticket resolution works through the API, but adding the expert's answer back into the searchable knowledge store has not yet been verified.
- The downstream Inbox Agent and Meeting-to-Scope integrations are not documented as completed here.

## Repository layout

```text
AI-Tech-Consultant/
└── task1-knowledge-brain/
    ├── app/
    ├── ingestion/
    ├── retrieval/
    ├── multimodal/
    ├── evaluation/
    ├── tests/
    └── daily_refresh.py
```
