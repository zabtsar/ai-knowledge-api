
from app.rag.retrieval_pipeline import retrieve_and_rerank
from app.rag.answer_generator import generate_answer
from app.rag.query_rewriter import rewrite_question
from app.rag.memory import (
    get_conversation_history,
    save_conversation
)


def rag_pipeline(question: str, session_id: str) -> dict:

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    if not session_id or not session_id.strip():
        raise ValueError("Session ID tidak boleh kosong.")

    # 1. Ambil 5 percakapan terakhir
    history = get_conversation_history(session_id)
    recent_history = history[-5:]

    history_parts = []

    for item in recent_history:
        history_parts.append(
            f"User: {item['question']}\n"
            f"Assistant: {item['answer']}"
        )

    conversation_history = "\n".join(history_parts)

    # 2. Rewrite pertanyaan berdasarkan history
    standalone_question = rewrite_question(
        question=question,
        history=conversation_history
    )

    print("\n========== QUERY REWRITING DEBUG ==========")
    print("Original question:", question)
    print("Standalone question:", standalone_question)
    print("===========================================\n")

    # 3. Retrieval dan reranking
    results = retrieve_and_rerank(standalone_question)

    if not results:
        answer = (
            "Maaf, informasi yang relevan tidak ditemukan dalam dokumen."
        )

        save_conversation(session_id, question, answer)

        return {
            "question": question,
            "answer": answer,
            "sources": []
        }

    # 4. Susun context dokumen
    context_parts = []

    for index, result in enumerate(results, start=1):
        context_parts.append(
            f"""
Sumber {index}: {result['document_name']}
Halaman: {result.get('page_number')}
Isi:
{result['text']}
"""
        )

    context = "\n".join(context_parts)

    # 5. Generate jawaban
    answer = generate_answer(
        question=question,
        context=context,
        history=conversation_history
    )

    # 6. Simpan percakapan
    save_conversation(session_id, question, answer)

    # 7. Susun metadata sumber
    sources = []

    for result in results:
        sources.append({
            "document_name": result["document_name"],
            "chunk_index": result["chunk_index"],
            "page_number": result.get("page_number"),
            "similarity": result["similarity"],
            "rerank_score": result.get("rerank_score")
        })

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
