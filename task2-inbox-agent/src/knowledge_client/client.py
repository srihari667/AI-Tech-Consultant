
import requests

KNOWLEDGE_BRAIN_URL = "http://127.0.0.1:8000"


def ask_knowledge_brain(question):
    try:
        response = requests.post(
            f"{KNOWLEDGE_BRAIN_URL}/ask",
            json={"question": question},
            timeout=120
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        return {
            "answered": False,
            "answer": "Knowledge Brain is unavailable.",
            "sources": [],
            "error": str(error)
        }
