
"""
Knowledge Brain - Answer Builder

Creates source-grounded answers from the Brilliant Directories
knowledge base without requiring a paid LLM API.
"""

import re
from typing import Any, Optional

from retrieval.vector_store import search_knowledge


# ==========================================
# 1. CONFIGURATION
# ==========================================

MAX_DISTANCE = 0.55
DEFAULT_RESULTS = 3

ABSTENTION_MESSAGE = (
    "I could not find enough relevant information "
    "in the Brilliant Directories knowledge base "
    "to answer this question. Please contact support "
    "for further assistance."
)


# ==========================================
# 2. CLEAN RETRIEVED CONTENT
# ==========================================

def clean_content(content: str, title: str = "") -> str:
    """Remove duplicated headings and unnecessary whitespace."""

    if not content:
        return ""

    text = content.strip()

    # Remove an initial article headings line.
    text = re.sub(
        r"^Article headings:.*?(?:\n|$)",
        "",
        text,
        flags=re.IGNORECASE
    )

    # Remove a repeated article title at the beginning.
    if title:
        text = re.sub(
            r"^\s*" + re.escape(title) + r"\s*",
            "",
            text,
            count=1,
            flags=re.IGNORECASE
        )

    # Normalize excessive whitespace.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# ==========================================
# 3. GET RESULT FIELDS SAFELY
# ==========================================

def get_result_value(
    result: dict[str, Any],
    primary_key: str,
    alternate_key: str,
    default: str = ""
) -> str:

    value = result.get(primary_key)

    if value is None:
        value = result.get(alternate_key, default)

    return str(value or default)


# ==========================================
# 4. BUILD ANSWER
# ==========================================

def build_answer(
    question: str,
    number_of_results: int = DEFAULT_RESULTS,
    search_results: Optional[list[dict[str, Any]]] = None
) -> dict[str, Any]:

    question = question.strip()

    if not question:
        return {
            "question": question,
            "answer": "Please enter a question.",
            "answered": False,
            "total_sources": 0,
            "sources": []
        }

    # Retrieve results unless the API already supplied them.
    if search_results is None:
        results = search_knowledge(
            question=question,
            number_of_results=number_of_results
        )
    else:
        results = search_results

    if not results:
        return {
            "question": question,
            "answer": ABSTENTION_MESSAGE,
            "answered": False,
            "total_sources": 0,
            "sources": []
        }

    # Keep only results within the relevance threshold.
    relevant_results = []

    for result in results:
        distance = result.get("distance")

        if distance is None:
            continue

        try:
            if float(distance) <= MAX_DISTANCE:
                relevant_results.append(result)
        except (TypeError, ValueError):
            continue

    if not relevant_results:
        return {
            "question": question,
            "answer": ABSTENTION_MESSAGE,
            "answered": False,
            "total_sources": 0,
            "sources": []
        }

    # ======================================
    # 5. PREPARE ANSWER AND SOURCES
    # ======================================

    answer_parts = []
    sources = []
    seen_urls = set()

    for result in relevant_results:

        title = get_result_value(
            result,
            "title",
            "article_title",
            "Untitled article"
        )

        url = get_result_value(
            result,
            "url",
            "article_url"
        )

        raw_content = get_result_value(
            result,
            "content",
            "content"
        )

        chunk_id = get_result_value(
            result,
            "chunk_id",
            "chunk_id"
        )

        content = clean_content(raw_content, title)

        if content:
            answer_parts.append(content)

        if url and url not in seen_urls:
            sources.append({
                "article_title": title,
                "source_url": url,
                "chunk_id": chunk_id
            })

            seen_urls.add(url)

    # Do not claim to have answered without evidence and citations.
    if not answer_parts or not sources:
        return {
            "question": question,
            "answer": ABSTENTION_MESSAGE,
            "answered": False,
            "total_sources": 0,
            "sources": []
        }

    # Avoid repeating identical retrieved passages.
    unique_parts = list(dict.fromkeys(answer_parts))

    answer = "\n\n".join(unique_parts)

    answer += (
        "\n\nFor complete instructions, please review "
        "the cited source article(s)."
    )

    return {
        "question": question,
        "answer": answer,
        "answered": True,
        "total_sources": len(sources),
        "sources": sources
    }


# ==========================================
# 6. RUN A MANUAL TEST
# ==========================================

if __name__ == "__main__":

    test_question = "Can I send a mass email campaign?"

    response = build_answer(test_question)

    print("\nKNOWLEDGE BRAIN ANSWER")
    print("=" * 60)

    print("\nQuestion:")
    print(response["question"])

    print("\nAnswer:")
    print(response["answer"])

    print("\nSources:")

    for source in response["sources"]:
        print("-", source["article_title"])
        print("-", source["source_url"])
        print("Chunk ID:", source["chunk_id"])

    print("\nAnswered:", response["answered"])
    print("Total sources:", response["total_sources"])
