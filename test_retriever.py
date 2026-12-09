
from app.rag.retriever import search_similar_documents


def test_retriever():
    question = "Apa yang dimaksud dengan sequence diagram?"

    try:
        results = search_similar_documents(question)

        print("=== VECTOR SEARCH RESULT ===")
        print("Pertanyaan:", question)
        print("Jumlah hasil:", len(results))
        
        for index, result in enumerate(results, start=1):
            print(f"\nHasil ke-{index}")
            print("Nama dokumen:", result["document_name"])
            print("Chunk index:", result["chunk_index"])
            print("Page number:", result["page_number"])
            print("Similarity:", result["similarity"])
            print("Isi:", result["text"][:300])


    except Exception as error:
        print("Vector search gagal:", error)


if __name__ == "__main__":
    test_retriever()
