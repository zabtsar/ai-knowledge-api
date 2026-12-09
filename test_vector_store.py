
from app.rag.vector_store import get_collection


def test_vector_store():
    try:
        collection = get_collection()

        # Menghitung jumlah dokumen di collection
        total_documents = collection.count_documents(
            {},
            upper_bound=1000
        )

        print("=== ASTRA DB VERIFICATION ===")
        print("Total dokumen tersimpan:", total_documents)

        # Mengambil maksimal 3 data untuk diperiksa
        results = collection.find(
            {},
            limit=3,
            projection={
                "text": 1,
                "document_name": 1,
                "chunk_index": 1
            }
        )

        print("\n=== SAMPLE DATA ===")

        for index, document in enumerate(results, start=1):
            print(f"\nData ke-{index}")
            print("Nama file:", document.get("document_name"))
            print("Chunk index:", document.get("chunk_index"))
            print("Isi:", document.get("text", "")[:150])

    except Exception as error:
        print("Verifikasi gagal:", error)


if __name__ == "__main__":
    test_vector_store()
