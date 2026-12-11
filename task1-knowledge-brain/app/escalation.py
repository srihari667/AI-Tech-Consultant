
"""
Human Escalation System

Stores questions that need review by a human support team.
"""

import json
import uuid

from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# ==========================================
# 1. FILE LOCATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

ESCALATION_FILE = BASE_DIR / "escalations.jsonl"


# ==========================================
# 2. CREATE AN ESCALATION
# ==========================================

def create_escalation(
    question: str,
    reason: str = "The Knowledge Brain could not answer."
) -> dict[str, Any]:

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    escalation = {
        "ticket_id": str(uuid.uuid4()),
        "question": question,
        "reason": reason,
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "resolution": None
    }

    ESCALATION_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        ESCALATION_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(escalation, ensure_ascii=False) + "\n"
        )

    return escalation


# ==========================================
# 3. GET ALL ESCALATIONS
# ==========================================

def get_escalations(
    status: str | None = None
) -> list[dict[str, Any]]:

    if not ESCALATION_FILE.exists():
        return []

    escalations = []

    with open(
        ESCALATION_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if not line.strip():
                continue

            escalation = json.loads(line)

            if status is None or escalation["status"] == status:
                escalations.append(escalation)

    return escalations


# ==========================================
# 4. RESOLVE AN ESCALATION
# ==========================================

def resolve_escalation(
    ticket_id: str,
    resolution: str
) -> dict[str, Any] | None:

    if not resolution.strip():
        raise ValueError("Resolution cannot be empty.")

    escalations = get_escalations()

    ticket_found = False

    for escalation in escalations:

        if escalation["ticket_id"] == ticket_id:

            escalation["status"] = "resolved"
            escalation["resolution"] = resolution
            escalation["updated_at"] = (
                datetime.now(timezone.utc).isoformat()
            )

            ticket_found = True
            break

    if not ticket_found:
        return None

    # Rewrite the file with updated records.
    with open(
        ESCALATION_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        for escalation in escalations:

            file.write(
                json.dumps(escalation, ensure_ascii=False) + "\n"
            )

    return next(
        item for item in escalations
        if item["ticket_id"] == ticket_id
    )


# ==========================================
# 5. MANUAL TEST
# ==========================================

if __name__ == "__main__":

    print("\nHUMAN ESCALATION SYSTEM")
    print("=" * 50)

    ticket = create_escalation(
        question="How can I configure a custom feature?",
        reason="The Knowledge Brain needs human assistance."
    )

    print("\nNew escalation created:")
    print(json.dumps(ticket, indent=4))

    print("\nPending escalations:")
    pending = get_escalations(status="pending")

    for item in pending:
        print(item["ticket_id"], "-", item["question"])

    resolved = resolve_escalation(
        ticket_id=ticket["ticket_id"],
        resolution="A support specialist will review this request."
    )

    print("\nResolution result:")
    print(json.dumps(resolved, indent=4))

    print("\nEscalation system test completed.")
