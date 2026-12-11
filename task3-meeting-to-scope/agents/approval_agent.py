
def review_proposal(proposal, approved=False, reviewer=""):
    """
    Keep the proposal pending until a human approves it.
    """

    if approved:
        return {
            "approval_status": "Approved",
            "reviewer": reviewer,
            "proposal": proposal
        }

    return {
        "approval_status": "Pending human approval",
        "reviewer": reviewer,
        "proposal": proposal
    }
