
import json
from pathlib import Path

from retrieval.vector_store import search_knowledge


# =====================================================
# 1. EVALUATION DATASET
# =====================================================

TEST_CASES = [

    {
        "question": "Can I send a mass email campaign?",
        "expected_keyword": "mass email",
        "expected_answer": True
    },

    {
        "question": "How do I create email accounts?",
        "expected_keyword": "email accounts",
        "expected_answer": True
    },

    {
        "question": "How can I set up a payment gateway?",
        "expected_keyword": "payment",
        "expected_answer": True
    },

    {
        "question": "How do I manage domain mailboxes?",
        "expected_keyword": "email",
        "expected_answer": True
    },

    {
        "question": "How do I configure a website menu?",
        "expected_keyword": "menu",
        "expected_answer": True
    },

    {
        "question": "How can I train a pet dog?",
        "expected_keyword": "",
        "expected_answer": False
    },

    {
        "question": "What is the capital of Japan?",
        "expected_keyword": "",
        "expected_answer": False
    }

]


# =====================================================
# 2. EVALUATION FUNCTION
# =====================================================

def evaluate_retrieval():

    print("\n" + "=" * 65)

    print("KNOWLEDGE BRAIN RETRIEVAL EVALUATION")

    print("=" * 65)

    results = []

    for index, test in enumerate(
        TEST_CASES,
        start=1
    ):

        question = test["question"]

        expected_keyword = test["expected_keyword"]

        expected_answer = test["expected_answer"]

        retrieved = search_knowledge(
            question,
            number_of_results=3
        )

        if not retrieved:

            found_keyword = False
            source_available = False
            top_distance = None

        else:

            combined_content = " ".join(
                result["content"].lower()
                for result in retrieved
            )

            found_keyword = (
                expected_keyword.lower()
                in combined_content
                if expected_keyword
                else False
            )

            source_available = all(
                bool(result["article_url"])
                for result in retrieved
            )

            top_distance = retrieved[0]["distance"]

        if expected_answer:

            passed = (
                found_keyword
                and source_available
            )

        else:

            # This is only a diagnostic check.
            # It does not prove the answer is unrelated.
            passed = not found_keyword

        result_record = {

            "question": question,

            "expected_answer": expected_answer,

            "keyword_found": found_keyword,

            "source_available": source_available,

            "top_distance": top_distance,

            "passed": passed

        }

        results.append(result_record)

        print(f"\nTEST {index}")

        print("Question:", question)

        print(
            "Expected answer:",
            expected_answer
        )

        print(
            "Keyword found:",
            found_keyword
        )

        print(
            "Source available:",
            source_available
        )

        print(
            "Top distance:",
            top_distance
        )

        print(
            "Result:",
            "PASS" if passed else "FAIL"
        )

    # =================================================
    # 3. CALCULATE RESULTS
    # =================================================

    total = len(results)

    passed_count = sum(
        result["passed"]
        for result in results
    )

    failed_count = total - passed_count

    accuracy = (
        passed_count / total * 100
        if total
        else 0
    )

    print("\n" + "=" * 65)

    print("EVALUATION SUMMARY")

    print("=" * 65)

    print("Total tests:", total)

    print("Passed:", passed_count)

    print("Failed:", failed_count)

    print(
        "Diagnostic pass rate:",
        round(accuracy, 2),
        "%"
    )

    # =================================================
    # 4. SAVE EVALUATION RESULTS
    # =================================================

    output_file = (
        Path(__file__).resolve().parent
        / "retrieval_evaluation.json"
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nResults saved to:")

    print(output_file)


# =====================================================
# 5. RUN EVALUATION
# =====================================================

if __name__ == "__main__":

    evaluate_retrieval()
