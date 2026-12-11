
def create_scope(analysis):
    """
    Create a project scope from meeting analysis.
    """

    scope = {
        "project_requirements": analysis.get("requirements", []),
        "removed_requirements": analysis.get("removed_requirements", []),
        "confirmed_decisions": analysis.get("decisions", []),
        "constraints": analysis.get("constraints", []),
        "open_questions": analysis.get("open_questions", []),
        "client_commitments": analysis.get("commitments", []),
        "deliverables": [],
        "exclusions": [],
        "acceptance_criteria": []
    }

    return scope
