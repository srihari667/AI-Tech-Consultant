
def create_proposal(scope, estimation):
    """
    Prepare a client proposal for human review.
    """

    proposal = {
        "project_scope": scope,
        "development_tasks": estimation.get("development_tasks", []),
        "estimated_hours": estimation.get("total_estimated_hours"),
        "timeline": "To be confirmed",
        "pricing": "To be confirmed",
        "client_responsibilities": scope.get("client_commitments", []),
        "risks_and_open_questions": scope.get("open_questions", []),
        "approval_status": "Pending human approval"
    }

    return proposal
