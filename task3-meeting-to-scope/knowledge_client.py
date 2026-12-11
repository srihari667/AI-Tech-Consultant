
import requests

KNOWLEDGE_BRAIN_URL = "http://127.0.0.1:8000/ask"


def ask_knowledge_brain(question):
    try:
        response = requests.post(
            KNOWLEDGE_BRAIN_URL,
            json={"question": question},
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        return {
            "error": str(error),
            "message": "Could not connect to Task 1 Knowledge Brain."
        }
