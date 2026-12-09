
from app.rag.vector_store import get_collection

collection = get_collection()

old_document_name = "tmpfexxnsfw.pdf"

# Hitung data sebelum dihapus
before = collection.count_documents(
    {"document_name": old_document_name},
    upper_bound=1000
)

print(f"Chunks sebelum dihapus: {before}")

# Hapus hanya dokumen dengan nama tersebut
if before > 0:
    result = collection.delete_many({
        "document_name": old_document_name
    })
    print("Data duplikat berhasil dihapus.")
else:
    print("Data duplikat tidak ditemukan.")

# Hitung ulang
after = collection.count_documents(
    {"document_name": old_document_name},
    upper_bound=1000
)

print(f"Chunks setelah dihapus: {after}")
