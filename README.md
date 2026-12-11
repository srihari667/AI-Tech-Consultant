# AI Tech Consultant

A multi-agent AI automation project combining a **Knowledge Brain**, **Inbox Agent**, and **Meeting-to-Scope Automation** to support business operations and project workflows.

## Project Overview

AI Tech Consultant is designed to demonstrate how AI-assisted systems can help organizations retrieve knowledge, process customer emails, analyze client meetings, and prepare structured business outputs.

The repository contains three main projects:

| Project | Description |
|---|---|
| Task 1 – Knowledge Brain | Retrieves relevant information from a knowledge base and supports human escalation for unanswered questions. |
| Task 2 – Inbox Agent | Processes incoming emails, classifies requests, uses knowledge-base information, and prepares drafts for human review. |
| Task 3 – Meeting-to-Scope | Analyzes meeting transcripts, identifies requirements and scope changes, checks product feasibility, and prepares proposals for human approval. |

## Repository Structure

```text
AI-Tech-Consultant/
│
├── task1-knowledge-brain/
│   ├── app/
│   ├── retrieval/
│   ├── data/
│   └── ...
│
├── task2-inbox-agent/
│   ├── ...
│
├── task3-meeting-to-scope/
│   ├── agents/
│   │   ├── transcript_analyst.py
│   │   ├── scope_agent.py
│   │   ├── estimation_agent.py
│   │   ├── proposal_agent.py
│   │   ├── change_agent.py
│   │   └── approval_agent.py
│   │
│   ├── data/
│   │   ├── transcripts/
│   │   │   ├── meeting1.txt
│   │   │   ├── meeting2.txt
│   │   │   └── meeting3.txt
│   │   │
│   │   └── output/
│   │
│   ├── evaluation/
│   ├── tests/
│   ├── knowledge_client.py
│   └── main.py
│
├── .gitignore
├── AI_LOG.md
├── DESIGN.md
├── EVALS.md
├── README.md
└── main.py
```

## Task 1 – Knowledge Brain

### Objective

Build a knowledge retrieval system that helps users find relevant information from existing documentation.

### Key capabilities

- Crawls and processes documentation.
- Extracts text and creates searchable chunks.
- Stores vector embeddings in a Chroma database.
- Retrieves relevant information for user questions.
- Provides API access to the knowledge base.
- Supports escalation when the system cannot confidently answer a question.

### API

Base URL:

```text
http://127.0.0.1:8000
```

The API includes question-answering, search, and escalation workflows.

## Task 2 – Inbox Agent

### Objective

Build an email-processing workflow that helps classify incoming emails and prepare responses using available knowledge.

### Key capabilities

- Reads incoming email records.
- Classifies email requests.
- Uses the Knowledge Brain to retrieve relevant information.
- Generates response drafts.
- Supports human review before sending.
- Records feedback and handles unanswered questions through escalation.

The workflow is designed to keep human review in the response process.

## Task 3 – Meeting-to-Scope Automation

### Objective

Convert client meeting discussions into structured project requirements, scope documents, estimates, and proposals.

### Workflow

1. Read client meeting transcripts.
2. Analyze requirements, decisions, constraints, commitments, and open questions.
3. Create the original project scope from the first meeting.
4. Check requirements against the Knowledge Brain.
5. Analyze follow-up meetings.
6. Compare updated requirements against the original scope.
7. Identify added, removed, and modified requirements.
8. Prepare development estimates with assumptions.
9. Generate a project proposal.
10. Submit the proposal for human approval.

### Agents

| Agent | Responsibility |
|---|---|
| Transcript Analyst | Extracts information from meeting transcripts. |
| Scope Agent | Creates structured project scope. |
| Estimation Agent | Organizes development tasks and estimates. |
| Proposal Agent | Prepares a client proposal. |
| Change Agent | Compares original and updated scope. |
| Approval Agent | Supports human review and approval. |

### Meeting transcripts

The transcript folder contains:

- `meeting1.txt` – Initial customer support dashboard requirements.
- `meeting2.txt` – Follow-up changes, including customer satisfaction scores, agent filters, and removal of Excel export.
- `meeting3.txt` – Further requirements for weekly trends and desktop/mobile support.

These files currently provide example inputs for the workflow. Actual role-played client meeting transcripts should be collected and used for final evaluation.

### Generated outputs

The pipeline saves structured JSON files in:

```text
task3-meeting-to-scope/data/output/
```

Expected outputs include:

- `meeting_analysis.json`
- `original_scope.json`
- `feasibility_results.json`
- `updated_scope.json`
- `change_report.json`
- `estimation.json`
- `proposal.json`

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| FastAPI | Knowledge Brain API |
| ChromaDB | Vector storage and retrieval |
| Python Requests | API communication |
| JSON | Structured inputs and outputs |
| Git | Version control |
| GitHub | Source-code hosting |
| VS Code | Development environment |

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/srihari667/AI-Tech-Consultant.git
```

### 2. Open the project

```bash
cd AI-Tech-Consultant
```

### 3. Create a Python virtual environment

```bash
python -m venv .venv313
```

### 4. Activate the environment

**Windows PowerShell:**

```powershell
.\.venv313\Scripts\Activate.ps1
```

### 5. Install dependencies

Install the dependencies listed in the relevant task's `requirements.txt` file, where provided.

For example:

```bash
pip install -r task1-knowledge-brain/requirements.txt
```

```bash
pip install -r task2-inbox-agent/requirements.txt
```

```bash
pip install -r task3-meeting-to-scope/requirements.txt
```

If a task does not yet contain a requirements file, its dependencies must be installed separately.

## Running the Projects

### Start Task 1 – Knowledge Brain

Open a terminal:

```powershell
cd task1-knowledge-brain
```

Start the API:

```powershell
python -m uvicorn app.main:app --reload
```

The API should be available at:

```text
http://127.0.0.1:8000
```

Keep this terminal running when another project needs to access the Knowledge Brain.

### Run Task 2 – Inbox Agent

Open another terminal, navigate to the Task 2 folder, activate the Python environment, and run its main application script.

### Run Task 3 – Meeting-to-Scope

Open another terminal:

```powershell
cd task3-meeting-to-scope
```

Run:

```powershell
python main.py
```

The Task 3 workflow uses the meeting transcripts stored in `data/transcripts/` and saves generated results in `data/output/`.

## Human Review and Responsible Automation

Human review is an important part of the project.

- Generated email drafts should be reviewed before sending.
- Unanswered knowledge questions should be escalated.
- Project proposals should be reviewed before being shared with clients.
- Estimates, delivery dates, and pricing should be confirmed by responsible people.
- Unconfirmed requirements should remain open questions rather than being treated as approved decisions.

## Current Development Notes

This repository is under active development.

Some workflows use rule-based Python logic, and the completeness of AI model integration, evaluation, approval controls, and automated testing must be verified against the final implementation.

The presence of an agent module does not by itself mean that it is fully AI-powered or production-ready.

## Future Improvements

- Integrate and evaluate suitable language models.
- Improve transcript analysis and requirement extraction.
- Add evidence references and timestamps to extracted requirements.
- Improve follow-up meeting comparison.
- Add comprehensive automated evaluation cases.
- Strengthen human approval and audit history.
- Improve error handling and API reliability.
- Add complete setup and deployment documentation.

## Author

**Sriharikrishna Agnihotram**

GitHub: https://github.com/srihari667

## License

This project is currently provided for learning, development, and demonstration purposes. A formal open-source license can be added separately.
