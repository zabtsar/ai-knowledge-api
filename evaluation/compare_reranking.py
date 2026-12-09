
import json
from pathlib import Path

from app.rag.retriever import search_similar_documents
from app.rag.retrieval_pipeline import retrieve_and_rerank


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "reranking_test_cases.json"

K = 4


def load_test_cases():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_metrics(results, relevant_chunks):
    retrieved_chunks = [
        item.get("chunk_index")
        for item in results
    ]

    if not relevant_chunks:
        return {
            "precision": None,
            "recall": None,
            "mrr": None
        }

    relevant_retrieved = [
        chunk for chunk in retrieved_chunks
        if chunk in relevant_chunks
    ]

    precision = len(relevant_retrieved) / K

    recall = (
        len(set(relevant_retrieved)) /
        len(set(relevant_chunks))
    )

    mrr = 0.0

    for rank, chunk in enumerate(retrieved_chunks, start=1):
        if chunk in relevant_chunks:
            mrr = 1 / rank
            break

    return {
        "precision": precision,
        "recall": recall,
        "mrr": mrr
    }


def evaluate_method(test_cases, method_name):
    all_metrics = []
    unanswerable_results = []

    print("\n" + "=" * 60)
    print("METHOD:", method_name)
    print("=" * 60)

    for case in test_cases:
        question = case["question"]
        relevant_chunks = case["relevant_chunks"]
        expected = case["expected_behavior"]

        print("\nQuestion:", question)

        if method_name == "Baseline":
            results = search_similar_documents(question)
        else:
            results = retrieve_and_rerank(question)

        retrieved_chunks = [
            item.get("chunk_index")
            for item in results
        ]

        print("Retrieved chunks:", retrieved_chunks)

        if expected == "not_found":
            false_positive = len(results) > 0

            unanswerable_results.append(
                not false_positive
            )

            print(
                "Unanswerable result:",
                "FALSE POSITIVE" if false_positive else "CORRECT"
            )
            continue

        metrics = calculate_metrics(
            results,
            relevant_chunks
        )

        all_metrics.append(metrics)

        print("Precision@4:", round(metrics["precision"], 4))
        print("Recall@4:", round(metrics["recall"], 4))
        print("MRR:", round(metrics["mrr"], 4))

    if not all_metrics:
        return {}

    average_metrics = {
        key: sum(item[key] for item in all_metrics)
        / len(all_metrics)
        for key in ["precision", "recall", "mrr"]
    }

    unanswerable_accuracy = (
        sum(unanswerable_results) / len(unanswerable_results)
        if unanswerable_results else None
    )

    return {
        **average_metrics,
        "unanswerable_accuracy": unanswerable_accuracy
    }


def main():
    test_cases = load_test_cases()

    baseline = evaluate_method(
        test_cases,
        "Baseline"
    )

    advanced = evaluate_method(
        test_cases,
        "Advanced RAG"
    )

    print("\n" + "=" * 60)
    print("COMPARISON RESULTS")
    print("=" * 60)

    print("\nMetric          Baseline      Advanced RAG")

    for metric in [
        "precision",
        "recall",
        "mrr",
        "unanswerable_accuracy"
    ]:
        print(
            f"{metric:<16}"
            f"{str(round(baseline[metric], 4) if baseline.get(metric) is not None else 'N/A'):<14}"
            f"{round(advanced[metric], 4) if advanced.get(metric) is not None else 'N/A'}"
        )


if __name__ == "__main__":
    main()
