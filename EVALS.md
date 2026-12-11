
# EVALS — AI Tech Consultant

## 1. Evaluation Objective

The purpose of evaluation is to check whether Task 1 can:

- Retrieve relevant help-center content.
- Answer questions using available knowledge.
- Provide article source information.
- Abstain when there is insufficient evidence.
- Create and resolve human-escalation tickets.
- Support reliable ingestion and refresh of knowledge.

The assignment requires at least 20 evaluation cases per task and model comparisons supported by evaluation results. The 20 Task 1 test cases are drafted in `task1-knowledge-brain/evaluation/task1_test_cases.json`.

## 2. Manual API Smoke-Test Results

Seven API behaviors were manually exercised during development.

| No. | Test | Expected Behavior | Observed Result | Status |
|---|---|---|---|---|
| 1 | GET `/health` | Return service health | HTTP 200; healthy response | PASS |
| 2 | POST `/search` with a Mailboxes query | Return relevant knowledge results | HTTP 200; three results returned, including a relevant article | PASS |
| 3 | POST `/ask` with a mailbox question | Return an answer and source information | HTTP 200; answer returned with three sources | PASS |
| 4 | POST `/ask` with an unrelated Mars-weather question | Abstain and avoid unsupported information | `answered: false`; zero sources; pending escalation created | PASS |
| 5 | GET `/escalations` | List escalation records | Tickets returned | PASS |
| 6 | POST `/escalations` | Create a pending ticket | New ticket created with pending status | PASS |
| 7 | POST `/escalations/{ticket_id}/resolve` | Save the expert resolution | Initially returned HTTP 404; after restarting the API, retry returned HTTP 200 | PASS after retry |

These are manual smoke checks, not the execution of the full evaluation suite. The initial resolution failure is retained here for transparency.

## 3. Draft Test Coverage

The 20 test cases are stored in:

`task1-knowledge-brain/evaluation/task1_test_cases.json`

The intended coverage includes:

| Area | What to Check |
|---|---|
| Direct answers | Whether a question about a known article receives a relevant answer |
| Multi-article questions | Whether information from multiple relevant articles can be retrieved |
| Image OCR | Whether text extracted from an image can be retrieved with its parent article context |
| Citations | Whether returned sources identify the supporting articles |
| Abstention | Whether unknown or unsupported questions are left unanswered |
| Human escalation | Whether an unanswered question creates a ticket and the ticket can be resolved |
| Sitemap updates | Whether new and changed articles are detected |
| Removed articles | Whether removed content stops appearing in retrieval results |
| Ingestion recovery | Whether processing can recover after an interruption |
| API errors | Whether invalid requests are handled appropriately |

The full 20-case suite has not yet been executed. Individual expected results and observed results must be recorded as each case is run.

## 4. Model Comparison

No Claude API integration or model comparison has been completed.

The assignment requires candidate model choices to be supported by 20–30 evaluation cases for each model-choice decision. The same evaluation questions should be used for each candidate so that the results are comparable.

| Evaluation Dimension | Current Result |
|---|---|
| Answer quality | Not measured |
| Citation correctness | Not fully measured |
| Abstention quality | One manual unknown-question check passed |
| Latency | Not measured |
| API cost | Not measured |
| Claude comparison | Pending |

Do not treat the current local retrieval and answer-builder implementation as Claude integration.

## 5. Evaluation Procedure

For each test case:

1. Submit the test question or request to the relevant API endpoint.
2. Record the actual response.
3. Check whether the result matches the expected behavior.
4. Verify article sources and links where applicable.
5. Record the result as PASS or FAIL.
6. Describe the failure and the corrective action, if needed.

For model comparisons, run the same questions against each candidate model and record answer quality, citation correctness, latency, and cost using actual measurements.

## 6. Current Summary

- Draft Task 1 test cases: 20.
- Manually exercised API checks: 7.
- Manual smoke checks passed after the resolution retry: 7.
- Full Task 1 evaluation suite: Pending.
- Model comparison: Pending.
- Quality, cost, and latency measurements: Pending.
- Claude integration: Pending.
- Task 2 and Task 3 evaluation results: Not recorded in this file.

## 7. Remaining Evaluation Work

1. Execute all 20 Task 1 test cases.
2. Add actual observed results and evidence for every case.
3. Test new, updated, and removed article behavior.
4. Test image retrieval and parent-article association.
5. Verify that expert resolutions become searchable knowledge.
6. Connect Claude and conduct the required model evaluation when API access is available.
7. Create and execute at least 20 test cases each for Task 2 and Task 3.
8. Measure and report quality, cost, and speed using actual test results.
