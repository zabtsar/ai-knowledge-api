
from app.rag.retriever import search_similar_documents
from app.rag.answer_generator import generate_answer


def test_rag():
    question = "Apa yang dimaksud dengan sequence diagram?"

    try:
        print("Mencari informasi di Astra DB...")

        results = search_similar_documents(question)

        if not results:
            print("Tidak ditemukan dokumen yang relevan.")
            return

        # Menggabungkan hasil pencarian menjadi context
        context_parts = []

        for index, result in enumerate(results, start=1):
            context_parts.append(
                f"""
Sumber {index}: {result['document_name']}
Chunk: {result['chunk_index']}
Isi:
{result['text']}
"""
            )

        context = "\n".join(context_parts)

        print("Berhasil menemukan", len(results), "chunks.")
        print("\nMengirim context ke Gemini...")

        answer = generate_answer(
            question=question,
            context=context
        )

        print("\n=== RAG ANSWER ===")
        print("Pertanyaan:", question)
        print("\nJawaban:")
        print(answer)

        print("\n=== SOURCES ===")

        for result in results:
            print(
                f"- {result['document_name']} "
                f"(chunk {result['chunk_index']})"
            )

    except Exception as error:
        print("RAG gagal:", error)


if __name__ == "__main__":
    test_rag()
