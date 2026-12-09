
import json

from app.rag.retriever import search_similar_documents
from app.rag.answer_generator import generate_answer
from app.rag.memory import (
    get_conversation_history,
    save_conversation
)
from app.rag.answer_quality_evaluator import (
    evaluate_answer_quality
)


TEST_CASES_PATH = "evaluation/rag_test_cases.json"


def load_test_cases():
    with open(TEST_CASES_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_all_answers():
    test_cases = load_test_cases()

    relevancy_scores = []
    faithfulness_scores = []

    print("\n========== ANSWER QUALITY EVALUATION ==========")

    for case in test_cases:
        if case["expected_behavior"] != "answer":
            continue

        question = case["question"]
        session_id = f"answer-quality-{case['id']}"

        # 1. Ambil conversation history
        history = get_conversation_history(session_id)

        history_parts = []

        for item in history:
            history_parts.append(
                f"User: {item['question']}\n"
                f"Assistant: {item['answer']}"
            )

        conversation_history = "\n".join(history_parts)

        # 2. Ambil relevant chunks
        results = search_similar_documents(question)

        if not results:
            print(f"\nTest Case #{case['id']}: Context tidak ditemukan.")
            continue

        # 3. Susun context
        context_parts = []

        for index, result in enumerate(results, start=1):
            context_parts.append(
                f"""
Sumber {index}: {result['document_name']}
Chunk: {result['chunk_index']}
Halaman: {result.get('page_number')}
Isi:
{result['text']}
"""
            )

        context = "\n".join(context_parts)

        # 4. Generate answer
        answer = generate_answer(
            question=question,
            context=context,
            history=conversation_history
        )

        # 5. Simpan percakapan
        save_conversation(
            session_id,
            question,
            answer
        )

        # 6. Evaluasi jawaban
        evaluation = evaluate_answer_quality(
            question=question,
            answer=answer,
            context=context
        )

        relevancy = evaluation["answer_relevancy"]
        faithfulness = evaluation["faithfulness"]

        relevancy_scores.append(relevancy)
        faithfulness_scores.append(faithfulness)

        # 7. Tampilkan hasil
        print(f"\nTest Case #{case['id']}")
        print(f"Question: {question}")
        print(f"Answer: {answer}")

        print("\nAnswer Relevancy:")
        print(f"Score: {relevancy:.2f}")
        print(f"Reason: {evaluation['answer_relevancy_reason']}")

        print("\nFaithfulness:")
        print(f"Score: {faithfulness:.2f}")
        print(f"Reason: {evaluation['faithfulness_reason']}")

    # 8. Hitung rata-rata
    print("\n========== FINAL ANSWER QUALITY METRICS ==========")

    if relevancy_scores:
        avg_relevancy = sum(relevancy_scores) / len(relevancy_scores)
        avg_faithfulness = sum(faithfulness_scores) / len(faithfulness_scores)

        print(f"Total Evaluated: {len(relevancy_scores)}")
        print(f"Average Answer Relevancy: {avg_relevancy:.4f}")
        print(f"Average Faithfulness: {avg_faithfulness:.4f}")
    else:
        print("Tidak ada jawaban yang berhasil dievaluasi.")


if __name__ == "__main__":
    evaluate_all_answers()
