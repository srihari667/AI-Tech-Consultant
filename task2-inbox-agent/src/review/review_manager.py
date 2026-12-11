
from datetime import datetime


def review_draft(email_id, draft, decision, edited_draft=None, reviewer="Human Reviewer"):
    """
    Record a human review decision for an email draft.
    """

    if decision not in ["approved", "edited", "rejected"]:
        raise ValueError("Invalid review decision")

    final_draft = draft

    if decision == "edited":
        if not edited_draft:
            raise ValueError("Edited draft is required")
        final_draft = edited_draft

    return {
        "email_id": email_id,
        "original_draft": draft,
        "final_draft": final_draft,
        "decision": decision,
        "reviewer": reviewer,
        "reviewed_at": datetime.now().isoformat()
    }
