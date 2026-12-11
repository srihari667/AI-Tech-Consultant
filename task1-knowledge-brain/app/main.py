
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from retrieval.vector_store import search_knowledge
from retrieval.answer_builder import build_answer
from app.escalation import (
    create_escalation,
    get_escalations,
    resolve_escalation
)


# ==========================================
# 1. CREATE FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Knowledge Brain API",
    description="AI Tech Consultant - Task 1",
    version="1.1.0"
)


# ==========================================
# 2. REQUEST MODELS
# ==========================================

class SearchRequest(BaseModel):
    question: str = Field(min_length=3)
    number_of_results: int = Field(default=3, ge=1, le=10)


class EscalationRequest(BaseModel):
    question: str = Field(min_length=3)
    reason: str = Field(
        default="Human support requested."
    )


class ResolutionRequest(BaseModel):
    resolution: str = Field(min_length=3)


# ==========================================
# 3. HOME ENDPOINT
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to the Knowledge Brain API!",
        "status": "running",
        "task": "Task 1 - Knowledge Brain"
    }


# ==========================================
# 4. HEALTH ENDPOINT
# ==========================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Knowledge Brain API is working correctly"
    }


# ==========================================
# 5. SEARCH ENDPOINT
# ==========================================

@app.post("/search")
def search(request: SearchRequest):
    try:
        results = search_knowledge(
            question=request.question,
            number_of_results=request.number_of_results
        )

        return {
            "question": request.question,
            "total_results": len(results),
            "results": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# 6. ASK ENDPOINT
# ==========================================

@app.post("/ask")
def ask_question(request: SearchRequest):
    try:
        answer_result = build_answer(
            question=request.question,
            number_of_results=request.number_of_results
        )

        # Automatically create a ticket if no answer is available.
        escalation = None

        if not answer_result["answered"]:
            escalation = create_escalation(
                question=request.question,
                reason="The Knowledge Brain could not find enough relevant information."
            )

        return {
            "question": request.question,
            "answer": answer_result["answer"],
            "answered": answer_result["answered"],
            "total_sources": answer_result["total_sources"],
            "sources": answer_result["sources"],
            "escalation": escalation
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# 7. CREATE HUMAN ESCALATION
# ==========================================

@app.post("/escalations")
def submit_escalation(request: EscalationRequest):
    try:
        return create_escalation(
            question=request.question,
            reason=request.reason
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ==========================================
# 8. VIEW ESCALATIONS
# ==========================================

@app.get("/escalations")
def list_escalations(status: str | None = None):

    if status not in (None, "pending", "resolved"):
        raise HTTPException(
            status_code=400,
            detail="Status must be pending or resolved."
        )

    return {
        "total": len(get_escalations(status)),
        "escalations": get_escalations(status)
    }


# ==========================================
# 9. RESOLVE ESCALATION
# ==========================================

@app.post("/escalations/{ticket_id}/resolve")
def resolve_ticket(
    ticket_id: str,
    request: ResolutionRequest
):
    try:
        result = resolve_escalation(
            ticket_id=ticket_id,
            resolution=request.resolution
        )

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Escalation ticket not found."
            )

        return {
            "message": "Escalation resolved successfully.",
            "ticket": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
