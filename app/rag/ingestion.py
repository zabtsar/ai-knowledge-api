
import os

from app.rag.document_loader import extract_text_from_pdf
from app.rag.text_splitter import split_text
from app.rag.vector_store import store_chunks


def ingest_document(file_path: str, document_name: str = None) -> dict:
    print("Membaca dokumen PDF...")
    pages = extract_text_from_pdf(file_path)

    if not pages:
        raise ValueError("Tidak ada teks yang berhasil diekstrak dari PDF.")

    print("Memecah teks menjadi chunks...")
    chunks = split_text(pages)

    if not chunks:
        raise ValueError("Tidak ada chunk yang berhasil dibuat.")

    print("Membuat embedding dan menyimpan ke Astra DB...")

    if not document_name:
        document_name = os.path.basename(file_path)

    store_chunks(
        chunks=chunks,
        document_name=document_name
    )

    total_characters = sum(
        len(page["text"]) for page in pages
    )

    print("Document ingestion berhasil!")

    return {
        "document_name": document_name,
        "total_characters": total_characters,
        "total_chunks": len(chunks),
        "status": "success"
    }
