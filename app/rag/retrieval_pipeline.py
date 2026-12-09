
from app.rag.retriever import search_similar_documents
from app.rag.reranker import rerank_documents
from app.rag.retrieval_config import RETRIEVAL_TOP_K


def retrieve_and_rerank(question: str) -> list[dict]:

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    # Tahap 1: Retrieval
    retrieved_documents = search_similar_documents(
        question=question,
        top_k=RETRIEVAL_TOP_K,
        score_threshold=None
    )

    print("\n========== RETRIEVAL DEBUG ==========")
    print("Question:", question)
    print("Jumlah dokumen ditemukan:", len(retrieved_documents))

    for document in retrieved_documents:
        print(
            "Chunk:", document.get("chunk_index"),
            "| Page:", document.get("page_number"),
            "| Similarity:", document.get("similarity")
        )

    if not retrieved_documents:
        print("Tidak ada dokumen dari Astra DB.")
        return []

    # Tahap 2: Reranking
    reranked_documents = rerank_documents(
        question=question,
        documents=retrieved_documents
    )

    print("\n========== RERANK DEBUG ==========")
    print("Jumlah dokumen setelah reranking:", len(reranked_documents))

    for document in reranked_documents:
        print(
            "Chunk:", document.get("chunk_index"),
            "| Rerank Score:", document.get("rerank_score")
        )

    print("====================================\n")

    return reranked_documents
