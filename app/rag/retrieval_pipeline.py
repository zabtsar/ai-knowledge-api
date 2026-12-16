
from typing import Optional

from app.rag.retriever import search_similar_documents
from app.rag.reranker import rerank_documents
from app.rag.retrieval_config import RETRIEVAL_TOP_K


def retrieve_and_rerank(
    question: str,
    document_id: Optional[str] = None
) -> list[dict]:
    """
    Mengambil dokumen relevan dari Astra DB,
    kemudian mengurutkannya menggunakan reranker.

    Jika document_id None, pencarian dilakukan
    ke seluruh knowledge base.
    """

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    retrieved_documents = search_similar_documents(
        question=question,
        top_k=RETRIEVAL_TOP_K,
        score_threshold=None,
        document_id=document_id
    )

    if not retrieved_documents:
        return []

    return rerank_documents(
        question=question,
        documents=retrieved_documents
    )
