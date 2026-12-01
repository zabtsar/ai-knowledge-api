from app.rag.retrieval_pipeline import retrieve_and_rerank

def main():
    question = "Apa yang dimaksud dengan Sequence Diagram?"

    print("Pertanyaan:", question)
    print("\nMenjalankan retrieval pipeline...")

    results = retrieve_and_rerank(question)

    if not results:
        print("\nTidak ditemukan dokumen relevan.")
        return

    print(f"\nJumlah hasil: {len(results)}")

    for index, result in enumerate(results, start=1):
        print(f"\n--- Hasil {index} ---")
        print("Dokumen:", result["document_name"])
        print("Chunk:", result["chunk_index"])
        print("Halaman:", result["page_number"])
        print("Similarity:", result["similarity"])
        print("Rerank Score:", result["rerank_score"])
        print("Isi:", result["text"][:300])

if __name__ == "__main__":
    main()