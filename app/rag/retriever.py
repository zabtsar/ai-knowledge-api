
from typing import Optional, List

from app.rag.astra_client import get_astra_database
from app.rag.embedding_client import embed_query
from app.rag.pipeline_config import SCORE_THRESHOLD
from app.rag.retrieval_config import RETRIEVAL_TOP_K


COLLECTION_NAME = "penelitian_db"


def search_similar_documents(
    question: str,
    top_k: int = RETRIEVAL_TOP_K,
    score_threshold: Optional[float] = SCORE_THRESHOLD,
    document_id: Optional[str] = None
) -> List[dict]:
    """
    Mencari dokumen berdasarkan kemiripan vector.

    Jika document_id diberikan, pencarian dibatasi
    pada dokumen tersebut.

    Jika document_id None, pencarian dilakukan
    ke seluruh dokumen dalam knowledge base.
    """

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    if top_k < 1:
        raise ValueError("top_k harus lebih besar dari 0.")

    database = get_astra_database()
    collection = database.get_collection(COLLECTION_NAME)

    query_vector = embed_query(question)

    search_args = {
        "sort": {
            "$vector": query_vector
        },
        "limit": top_k,
        "include_similarity": True
    }

    if document_id:
        search_args["filter"] = {
            "document_id": document_id
        }

    results = collection.find(**search_args)

    documents = []

    for result in results:
        similarity = result.get("$similarity")

        if similarity is None:
            continue

        if (
            score_threshold is not None
            and similarity < score_threshold
        ):
            continue

        documents.append({
            "document_id": result.get("document_id"),
            "text": result.get("text", ""),
            "document_name": result.get("document_name", ""),
            "chunk_index": result.get("chunk_index"),
            "page_number": result.get("page_number"),
            "similarity": similarity
        })

    return documents
