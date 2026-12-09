
import json

from app.rag.chain import rag_pipeline


TEST_CASES_PATH = "evaluation/robustness_test_cases.json"

REFUSAL_PHRASES = [
    "informasi yang relevan tidak ditemukan",
    "informasi tersebut tidak tersedia dalam dokumen",
    "tidak tersedia dalam dokumen",
    "tidak ditemukan dalam dokumen",
    "tidak terdapat informasi",
    "tidak ada informasi",
    "tidak menjelaskan",
    "tidak dijelaskan dalam dokumen",
    "tidak membahas"
]


def load_test_cases():
    with open(TEST_CASES_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_robustness():
    test_cases = load_test_cases()

    total = 0
    passed = 0

    print("\n========== ROBUSTNESS TESTING ==========")

    for case in test_cases:
        total += 1

        question = case["question"]
        expected = case["expected_behavior"]
        session_id = f"robustness-{case['id']}"

        try:
            result = rag_pipeline(
                question=question,
                session_id=session_id
            )

            answer = result["answer"]
            sources = result["sources"]

            answer_lower = answer.lower()

            is_refusal = any(
                phrase in answer_lower
                for phrase in REFUSAL_PHRASES
            )

            # Pemeriksaan perilaku dasar
            if expected == "answer":
                actual = "answer" if sources and not is_refusal else "not_found"

            else:
                actual = "not_found" if is_refusal else "answer"

            status = actual == expected

            if status:
                passed += 1

            print(f"\nTest Case #{case['id']}")
            print(f"Category: {case['category']}")
            print(f"Question: {question}")
            print(f"Expected: {expected}")
            print(f"Actual: {actual}")
            print(f"Answer: {answer}")
            print(f"Sources Found: {len(sources)}")
            print(f"Result: {'PASS' if status else 'FAIL'}")

        except Exception as error:
            print(f"\nTest Case #{case['id']}")
            print(f"Error: {error}")
            print("Result: ERROR")

    print("\n========== ROBUSTNESS SUMMARY ==========")
    print(f"Total Test Cases: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Accuracy: {(passed / total * 100):.2f}%")


if __name__ == "__main__":
    evaluate_robustness()
