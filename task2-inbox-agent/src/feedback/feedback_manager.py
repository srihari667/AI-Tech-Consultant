
import json
import os
from datetime import datetime


FEEDBACK_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "..",
    "data",
    "feedback_history.jsonl"
)


def save_feedback(review_result):
    """
    Save a human review decision to the feedback history.
    """

    record = {
        **review_result,
        "feedback_recorded_at": datetime.now().isoformat()
    }

    os.makedirs(os.path.dirname(FEEDBACK_FILE), exist_ok=True)

    with open(FEEDBACK_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")

    return record
