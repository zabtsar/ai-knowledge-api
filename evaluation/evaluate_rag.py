
import json
from pathlib import Path

from app.rag.chain import rag_pipeline


BASE_DIR = Path(__file__).resolve().parent
TEST_CASES_FILE = BASE_DIR / "rag_test_cases.json"


def load_test_cases():
    with open(TEST_CASES_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_test_case(test_case):
    question = test_case["question"]
    expected_keywords = test_case["expected_keywords"]
    expected_behavior = test_case["expected_behavior"]

    session_id = f"evaluation-{test_case['id']}"

    try:
        result = rag_pipeline(
            question=question,
            session_id=session_id
        )

        answer = result["answer"]
        sources = result["sources"]

        answer_lower = answer.lower()

        matched_keywords = [
            keyword
            for keyword in expected_keywords
            if keyword.lower() in answer_lower
        ]

        keyword_score = (
            len(matched_keywords) / len(expected_keywords) * 100
            if expected_keywords else None
        )

        if expected_behavior == "answer":
            behavior_passed = bool(answer.strip()) and bool(sources)

        elif expected_behavior == "not_found":
            refusal_phrases = [
                "informasi yang relevan tidak ditemukan",
                "informasi tersebut tidak tersedia dalam dokumen",
                "tidak tersedia dalam dokumen",
                "tidak ditemukan dalam dokumen"
            ]
        
            behavior_passed = any(
                phrase in answer_lower
                for phrase in refusal_phrases
            )

        else:
            behavior_passed = False

        return {
            "id": test_case["id"],
            "question": question,
            "answer": answer,
            "total_sources": len(sources),
            "matched_keywords": matched_keywords,
            "keyword_score": keyword_score,
            "behavior_passed": behavior_passed
        }

    except Exception as error:
        return {
            "id": test_case["id"],
            "question": question,
            "error": str(error),
            "behavior_passed": False
        }


def run_evaluation():
    test_cases = load_test_cases()

    results = []

    print("========== RAG EVALUATION ==========")

    for test_case in test_cases:
        result = evaluate_test_case(test_case)
        results.append(result)

        print(f"\nTest Case #{result['id']}")
        print("Question:", result["question"])

        if "error" in result:
            print("Error:", result["error"])
            print("Status: FAILED")
            continue

        print("Answer:", result["answer"])
        print("Sources:", result["total_sources"])
        print("Matched Keywords:", result["matched_keywords"])

        if result["keyword_score"] is not None:
            print(f"Keyword Score: {result['keyword_score']:.2f}%")

        print(
            "Behavior:",
            "PASS" if result["behavior_passed"] else "FAIL"
        )

    successful_tests = sum(
        1 for result in results
        if result["behavior_passed"]
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print("Total Test Cases:", len(results))
    print("Passed:", successful_tests)
    print("Failed:", len(results) - successful_tests)

    if results:
        print(
            "Behavior Accuracy:",
            f"{successful_tests / len(results) * 100:.2f}%"
        )


if __name__ == "__main__":
    run_evaluation()
