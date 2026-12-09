
from app.rag.vector_store import get_collection

collection = get_collection()

document_name = "sample_jurnal.pdf"

total_chunks = collection.count_documents(
    {"document_name": document_name},
    upper_bound=1000
)

print(f"Jumlah chunks untuk {document_name}: {total_chunks}")
