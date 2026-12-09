
from app.rag.retriever import search_similar_documents


test_cases = [
    {
        "id": 1,
        "question": "Apa yang dimaksud dengan sequence diagram?",
        "relevant_chunks": [15]
    },
    {
        "id": 2,
        "question": "Bagaimana sequence diagram menggambarkan hubungan antar objek?",
        "relevant_chunks": [15]
    },
    {
        "id": 3,
        "question": "Bagaimana cara membuat kue bolu?",
        "relevant_chunks": []
    },
    {
        "id": 4,
        "question": "Apa fungsi activity diagram pada pencatatan transaksi penggunaan barang?",
        "relevant_chunks": [15]
    },
    {
        "id": 5,
        "question": "Apa hak akses yang dimiliki aktor Admin dalam sistem?",
        "relevant_chunks": [13]
    }
]


def evaluate_metrics():
    k = 3

    # Metrik keseluruhan
    all_precision = []
    all_reciprocal_rank = []

    # Metrik khusus pertanyaan yang bisa dijawab
    answerable_precision = []
    answerable_recall = []
    answerable_reciprocal_rank = []

    print("\n========== RETRIEVAL METRICS ==========")

    for case in test_cases:
        results = search_similar_documents(case["question"])

        retrieved_chunks = [
            result["chunk_index"] for result in results[:k]
        ]

        relevant_chunks = set(case["relevant_chunks"])
        retrieved_set = set(retrieved_chunks)

        relevant_retrieved = len(
            retrieved_set.intersection(relevant_chunks)
        )

        precision = relevant_retrieved / k

        reciprocal_rank = 0.0

        for rank, chunk_index in enumerate(
            retrieved_chunks, start=1
        ):
            if chunk_index in relevant_chunks:
                reciprocal_rank = 1 / rank
                break

        all_precision.append(precision)
        all_reciprocal_rank.append(reciprocal_rank)

        print(f"\nTest Case #{case['id']}")
        print(f"Retrieved: {retrieved_chunks}")
        print(f"Relevant: {sorted(relevant_chunks)}")
        print(f"Precision@{k}: {precision:.4f}")
        print(f"Reciprocal Rank: {reciprocal_rank:.4f}")

        # Hanya evaluasi pertanyaan yang jawabannya tersedia
        if relevant_chunks:
            recall = relevant_retrieved / len(relevant_chunks)

            answerable_precision.append(precision)
            answerable_recall.append(recall)
            answerable_reciprocal_rank.append(
                reciprocal_rank
            )

            print(f"Recall@{k}: {recall:.4f}")
        else:
            print("Recall@3: N/A (tidak ada relevant chunk)")
            print("Kategori: Unanswerable Query")

    print("\n========== OVERALL METRICS ==========")

    total = len(test_cases)

    print(
        f"Average Precision@{k}: "
        f"{sum(all_precision) / total:.4f}"
    )

    print(
        f"MRR: "
        f"{sum(all_reciprocal_rank) / total:.4f}"
    )

    print("\n========== ANSWERABLE QUERY METRICS ==========")

    if answerable_precision:
        total_answerable = len(answerable_precision)

        print(f"Total Answerable Queries: {total_answerable}")

        print(
            f"Average Precision@{k}: "
            f"{sum(answerable_precision) / total_answerable:.4f}"
        )

        print(
            f"Average Recall@{k}: "
            f"{sum(answerable_recall) / total_answerable:.4f}"
        )

        print(
            f"MRR: "
            f"{sum(answerable_reciprocal_rank) / total_answerable:.4f}"
        )


if __name__ == "__main__":
    evaluate_metrics()
