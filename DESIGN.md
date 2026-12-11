
# DESIGN — AI Tech Consultant

## 1. Problem and Goal

Customer-support teams repeatedly search help articles to answer product questions. This takes time, and the help center changes. Important instructions can also appear inside screenshots rather than article text.

Task 1 builds a reusable Knowledge Brain for the Brilliant Directories Solution Center. It collects help content, makes it searchable, answers questions with source references, and creates a human task when the evidence is insufficient.

Tasks 2 and 3 are intended to call Task 1 through its API rather than copy its internal code. The overall product is designed as one shared knowledge service with two downstream clients.

## 2. Implemented Task 1 Architecture

```mermaid
flowchart TD
    A[Brilliant Directories sitemap] --> B[Sitemap reader and crawler]
    B --> C[Article records and crawl manifest]
    C --> D[Article chunker]
    E[Image references] --> F[Sample OCR processor]
    F --> G[Image OCR context records]
    D --> H[ChromaDB vector store]
    G --> H
    I[User question] --> J[FastAPI]
    J --> K[Knowledge retrieval]
    H --> K
    K --> L[Answer builder]
    L --> M[Answer and source information]
    L --> N{Enough evidence?}
    N -- No --> O[Escalation JSONL]
    P[Human expert resolution] --> O
```

The diagram describes the current Task 1 implementation. The expert-answer feedback path into ChromaDB is not yet verified. Claude generation is not shown because a Claude API integration has not been completed.

## 3. Data Ingestion and Freshness

The source is the Brilliant Directories Solution Center sitemap:

https://support.brilliantdirectories.com/support/sitemap.xml

The crawler discovers article URLs and stores article data locally. The project has processed approximately 1,559 article URLs in the crawl run reported during development. The crawl manifest is used to track article processing and sitemap changes.

The refresh script coordinates crawling, chunking, and vector-store construction.

A daily Windows Task Scheduler entry is configured for 8:00 AM and points to `daily_refresh.py`. A manual run was initiated during development, but the final Task Scheduler Last Run Result has not been independently confirmed as successful.

The design goal is to detect new, changed, unchanged, and removed pages, reprocess changed content, and prevent removed pages from being returned. These behaviors still need a dedicated regression test for each change type.

## 4. Content Preparation and Retrieval

Article content is split into chunks and enriched with article metadata.

The embedding model used by the vector store is `all-MiniLM-L6-v2`. ChromaDB stores the embedded records and supports semantic retrieval.

The reported database verification showed 2,103 records: 2,093 article records and 10 image OCR records. These counts reflect the development snapshot that was checked and may change after a refresh.

The `/search` endpoint accepts a question and a requested result count. The response includes article title, article URL, chunk information, content type, and retrieved content.

The `/ask` endpoint uses the answer builder and returns the answer state and source records.

The answer builder applies a relevance threshold and can abstain when the retrieved evidence is insufficient. This behavior was manually tested with an unrelated question about weather on Mars. The API returned `answered: false`, no sources, and created a pending escalation ticket.

## 5. Image Handling

The assignment requires the system to understand what each relevant screenshot shows and preserve its relationship to the parent article. The current implementation is partial.

The crawler collected image references and associated metadata. A sample OCR processor used Tesseract to extract visible text from 10 images. Those OCR records were added to the vector database and associated with article metadata.

OCR can extract readable text, but it does not fully interpret visual layout, diagrams, arrows, or non-text UI meaning.

The project has not yet run a vision-capable model across all relevant images. Therefore, image understanding must be described as partial, not complete.

## 6. API and Human Escalation

FastAPI provides a documented interface at `/docs`.

The current endpoints are:

- `GET /` and `GET /health` for service status.
- `POST /search` for retrieval.
- `POST /ask` for answer generation from retrieved evidence.
- `POST /escalations` to create a ticket.
- `GET /escalations` to list tickets.
- `POST /escalations/{ticket_id}/resolve` to record a resolution.

Escalation records are stored in `task1-knowledge-brain/escalations.jsonl`.

The resolution endpoint was initially observed returning 404 during a test. After restarting the Uvicorn server and retrying, it returned HTTP 200. This was a server-session issue during the test, not a confirmed code correction.

Ticket resolution currently stores the expert's resolution in the escalation record. The separate requirement that approved expert answers flow back into searchable knowledge memory is not yet verified and remains open.

## 7. Three-Task Connection

```mermaid
flowchart LR
    KB[Task 1: Knowledge Brain API]
    IN[Task 2: Inbox Agent]
    MS[Task 3: Meeting to Scope]
    IN -->|HTTP API request| KB
    MS -->|HTTP API request| KB
```

Task 1 is the shared knowledge service.

Task 2 should use it to ground email drafts. Task 3 should use it to check whether a requested capability already exists before proposing custom development.

The downstream folders exist in the repository, but their working integration with Task 1 has not been verified in this documentation.

## 8. Technology Choices and Rationale

| Area | Current Choice | Reason / Status |
|---|---|---|
| Language | Python | Required language for Task 1 |
| API | FastAPI | Provides request validation and interactive API documentation |
| Vector Store | ChromaDB | Local vector database used by the retrieval pipeline |
| Embeddings | all-MiniLM-L6-v2 | Current local embedding model |
| OCR | Tesseract, pytesseract and Pillow | Used for sample image text extraction |
| Scheduling | Windows Task Scheduler | Configured to run the daily refresh script |
| LLM | Claude | Required by the brief, but not connected because API access and credits were unavailable during this implementation |

No measured comparison between Claude models or other answer-generation models has been completed. No LLM quality, latency, or cost figures should be claimed.

## 9. Features Deferred and Why

- Full visual understanding of every image: only 10 images have been OCR-processed. A vision model and broader image evaluation remain necessary.
- Claude answer generation: not connected without API access. The current implementation must not be represented as Claude-powered.
- Expert-answer ingestion into ChromaDB: resolution is implemented, but searchable-memory feedback has not been verified.
- Full evaluation and model comparison: the 20-case dataset exists, but only seven manual API smoke checks have been executed.
- Downstream integration: Task 2 and Task 3 calls to the API have not been demonstrated in the evidence reviewed here.

## 10. What Can Break

- The source sitemap or individual article pages may be unavailable or change format.
- Network interruptions can leave some pages unprocessed.
- OCR can miss text or misread small or low-quality screenshots.
- Similar articles can produce irrelevant retrieval results.
- A relevance threshold that is too high can cause unnecessary abstentions; one that is too low can allow unsupported answers.
- The API process must remain running while Swagger or another client is testing it.
- A scheduled task can fail because of environment, working-directory, permissions, or dependency issues.
- A resolved expert answer may not become searchable until the knowledge-update path is implemented.

## 11. Next Steps

1. Execute all 20 Task 1 evaluation cases and record failures.
2. Test new, changed, and removed sitemap pages, including interrupted ingestion recovery.
3. Expand image processing and add image-specific retrieval tests.
4. Implement and verify the expert-answer-to-memory workflow.
5. Connect Claude when credentials are available, then compare candidate configurations using the same evaluation set.
6. Verify the scheduled job's successful completion.
7. Integrate Task 2 and Task 3 through the documented API and test end-to-end workflows.
