
from app.rag.retriever import search_similar_documents
from app.rag.reranker import rerank_documents
from app.rag.retrieval_config import RETRIEVAL_TOP_K

def retrieve_and_rerank(question: str) -> list[dict]:

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    # Tahap 1: Mengambil kandidat dari Astra DB
    retrieved_documents = search_similar_documents(
        question=question,
        top_k=RETRIEVAL_TOP_K,
        score_threshold=None
    )

    if not retrieved_documents:
        return []

    # Tahap 2: Mengurutkan ulang kandidat menggunakan Gemini
    reranked_documents = rerank_documents(
        question=question,
        documents=retrieved_documents
    )

    return reranked_documents