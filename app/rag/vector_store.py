
from app.rag.astra_client import get_astra_database
from app.rag.embedding_client import embed_document


COLLECTION_NAME = "penelitian_db"


def get_collection():
    """Mengambil collection Astra DB."""
    database = get_astra_database()
    return database.get_collection(COLLECTION_NAME)



def store_chunks(chunks: list[dict], document_name: str):
    collection = get_collection()
    documents = []

    print(f"Total chunks yang akan disimpan: {len(chunks)}")

    # 1. Buat embedding
    for index, chunk in enumerate(chunks):
        text = chunk["text"]
        page_number = chunk["page_number"]

        vector = embed_document(text)

        document = {
            "$vector": vector,
            "text": text,
            "document_name": document_name,
            "chunk_index": index,
            "page_number": page_number
        }

        documents.append(document)

    # 2. Hapus data lama dengan nama yang sama
    if documents:
        print("Menghapus data lama...")
        collection.delete_many({
            "document_name": document_name
        })

        # 3. Simpan data baru
        print("Menyimpan chunks ke Astra DB...")
        result = collection.insert_many(documents)

        print("Insert result:", result)

        # 4. Verifikasi penyimpanan
        total = collection.count_documents(
            {},
            upper_bound=10000
        )

        print("Total dokumen dalam collection:", total)

        return result

    return None


def check_collection():
    collection = get_collection()

    print("\n========== COLLECTION DEBUG ==========")
    print("Collection name:", COLLECTION_NAME)

    print("Jumlah dokumen:", collection.count_documents({}, upper_bound=10000))
    sample = collection.find(
        {},
        limit=1
    )

    for document in sample:
        print("Contoh document:", document)

    print("======================================")