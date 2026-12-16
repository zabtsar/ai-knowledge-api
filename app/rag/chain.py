
from typing import Optional

from app.rag.retrieval_pipeline import retrieve_and_rerank
from app.rag.answer_generator import generate_answer
from app.rag.query_rewriter import rewrite_question
from app.rag.memory import (
    get_conversation_history,
    save_conversation
)


def rag_pipeline(
    question: str,
    session_id: str,
    document_id: Optional[str] = None
) -> dict:

    # =====================================
    # VALIDATION
    # =====================================

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    if not session_id or not session_id.strip():
        raise ValueError("Session ID tidak boleh kosong.")

    # =====================================
    # 1. CONVERSATION HISTORY
    # =====================================

    history = get_conversation_history(session_id)
    recent_history = history[-5:]

    history_parts = []

    for item in recent_history:
        history_parts.append(
            f"User: {item['question']}\n"
            f"Assistant: {item['answer']}"
        )

    conversation_history = "\n\n".join(history_parts)

    # =====================================
    # 2. QUERY REWRITING
    # =====================================

    standalone_question = rewrite_question(
        question=question,
        history=conversation_history
    )

    if not standalone_question or not standalone_question.strip():
        standalone_question = question

    # =====================================
    # 3. RETRIEVAL & RERANKING
    # =====================================

    results = retrieve_and_rerank(
        question=standalone_question,
        document_id=document_id
    )

    # =====================================
    # 4. HANDLE EMPTY RETRIEVAL
    # =====================================

    if not results:
        answer = (
            "Maaf, informasi yang relevan tidak ditemukan "
            "dalam knowledge base."
        )

        save_conversation(
            session_id,
            question,
            answer
        )

        return {
            "question": question,
            "answer": answer,
            "sources": []
        }

    # =====================================
    # 5. BUILD CONTEXT & SOURCE MAPPING
    # =====================================

    context_parts = []
    sources = []

    for index, result in enumerate(results, start=1):

        source_id = index

        document_id_source = result.get("document_id")
        document_name = result.get("document_name", "")
        chunk_index = result.get("chunk_index")
        page_number = result.get("page_number")
        similarity = result.get("similarity")
        rerank_score = result.get("rerank_score")
        text_content = result.get("text", "")

        context_parts.append(
            f"""
[SOURCE {source_id}]
Document ID: {document_id_source}
Document name: {document_name}
Chunk index: {chunk_index}
Page number: {page_number}
Similarity score: {similarity}
Rerank score: {rerank_score}

Document content:
{text_content}

[END SOURCE {source_id}]
"""
        )

        sources.append({
            "source_id": source_id,
            "document_id": document_id_source,
            "document_name": document_name,
            "chunk_index": chunk_index,
            "page_number": page_number,
            "similarity": similarity,
            "rerank_score": rerank_score
        })

    context = "\n".join(context_parts)

    # =====================================
    # 6. ANSWER GENERATION
    # =====================================

    answer = generate_answer(
        question=standalone_question,
        context=context,
        history=conversation_history
    )

    # =====================================
    # 7. SAVE CONVERSATION
    # =====================================

    save_conversation(
        session_id,
        question,
        answer
    )

    # =====================================
    # 8. RETURN RESPONSE
    # =====================================

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
