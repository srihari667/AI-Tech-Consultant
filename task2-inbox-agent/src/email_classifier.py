
def classify_email(email):
    """
    Classify customer emails by category and priority.
    """

    text = (
        email.get("subject", "") + " " +
        email.get("body", "")
    ).lower()

    # Email category
    if any(word in text for word in [
        "refund", "payment", "invoice", "charged",
        "subscription", "billing", "renewal"
    ]):
        category = "billing"

    elif any(word in text for word in [
        "complaint", "disappointed", "unhappy",
        "unacceptable", "manager", "poor service"
    ]):
        category = "complaint"

    elif any(word in text for word in [
        "password", "login", "account", "username",
        "contact number", "profile", "administrator"
    ]):
        category = "account_management"

    elif any(word in text for word in [
        "not working", "error", "failed", "failure",
        "slow", "outage", "not loading", "not responding"
    ]):
        category = "technical_issue"

    else:
        category = "how_to"

    # Email priority
    if any(word in text for word in [
        "urgent", "emergency", "outage",
        "unavailable", "security"
    ]):
        priority = "urgent"

    elif any(word in text for word in [
        "complaint", "refund", "charged twice",
        "deducted", "manager"
    ]):
        priority = "high"

    else:
        priority = "normal"

    return {
        "email_id": email.get("email_id"),
        "category": category,
        "priority": priority
    }
