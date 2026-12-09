
from app.rag.retriever import search_similar_documents


test_cases = [
    {
        "id": 1,
        "question": "Apa yang dimaksud dengan sequence diagram?",
        "expected": "relevant"
    },
    {
        "id": 2,
        "question": "Bagaimana sequence diagram menggambarkan hubungan antar objek?",
        "expected": "relevant"
    },
    {
        "id": 3,
        "question": "Bagaimana cara membuat kue bolu?",
        "expected": "not_found"
    }
]


def evaluate_retrieval():
    passed = 0

    print("\n========== RETRIEVAL QUALITY EVALUATION ==========")

    for case in test_cases:
        results = search_similar_documents(case["question"])

        expected = case["expected"]

        # Evaluasi berdasarkan keberadaan hasil retrieval
        if expected == "relevant":
            is_passed = len(results) > 0
        else:
            is_passed = len(results) == 0

        if is_passed:
            passed += 1

        print(f"\nTest Case #{case['id']}")
        print(f"Question: {case['question']}")
        print(f"Expected: {expected}")
        print(f"Retrieved Documents: {len(results)}")
        print(f"Behavior: {'PASS' if is_passed else 'FAIL'}")

        for result in results:
            print(
                f"\n  Page: {result.get('page_number')}"
                f"\n  Chunk Index: {result.get('chunk_index')}"
                f"\n  Similarity: {result.get('similarity'):.4f}"
                f"\n  Text: {result.get('text', '')[:500]}"
            )

    total = len(test_cases)

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total Test Cases: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Retrieval Accuracy: {(passed / total) * 100:.2f}%")


if __name__ == "__main__":
    evaluate_retrieval()
