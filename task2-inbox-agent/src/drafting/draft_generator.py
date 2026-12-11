
def generate_draft(email, knowledge_result):
    """
    Generate a customer email reply using Knowledge Brain results.
    """

    subject = email.get("subject", "")
    customer_message = email.get("body", "")

    if not knowledge_result.get("answered", False):
        return {
            "email_id": email.get("email_id"),
            "subject": f"Re: {subject}",
            "draft": (
                "Hello,\n\n"
                "Thank you for contacting us. "
                "We need our support team to review your request "
                "before providing an accurate response.\n\n"
                "We will follow up once we have more information.\n\n"
                "Best regards,\n"
                "Customer Support Team"
            ),
            "sources": [],
            "status": "needs_human_review"
        }

    answer = knowledge_result.get("answer", "")

    sources = knowledge_result.get("sources", [])

    return {
        "email_id": email.get("email_id"),
        "subject": f"Re: {subject}",
        "draft": (
            "Hello,\n\n"
            "Thank you for contacting us.\n\n"
            f"{answer}\n\n"
            "Please let us know if you need any further assistance.\n\n"
            "Best regards,\n"
            "Customer Support Team"
        ),
        "sources": sources,
        "status": "needs_human_review"
    }
