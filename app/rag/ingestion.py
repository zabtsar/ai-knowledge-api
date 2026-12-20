
import logging
import os
import uuid

from app.rag.document_loader import extract_text_from_pdf
from app.rag.text_splitter import split_text
from app.rag.vector_store import store_chunks

logger = logging.getLogger(__name__)

def ingest_document(
    file_path: str,
    document_name: str = None
) -> dict:
    """
    Memproses PDF dan menyimpannya ke shared knowledge base.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"File tidak ditemukan: {file_path}"
        )

    logger.info("Membaca dokumen PDF: %s", file_path)

    pages = extract_text_from_pdf(file_path)

    if not pages:
        raise ValueError(
            "Tidak ada teks yang berhasil diekstrak dari PDF."
        )

    logger.info(
        "Berhasil mengekstrak %s halaman.",
        len(pages)
    )

    logger.info("Memecah teks menjadi chunks...")

    chunks = split_text(pages)

    if not chunks:
        raise ValueError(
            "Tidak ada chunk yang berhasil dibuat."
        )

    if not document_name:
        document_name = os.path.basename(file_path)

    # Setiap upload mendapatkan ID unik
    document_id = str(uuid.uuid4())

    logger.info(
        "Memproses dokumen %s dengan ID %s. Total chunks: %s",
        document_name,
        document_id,
        len(chunks)
    )

    try:
        store_chunks(
            chunks=chunks,
            document_id=document_id,
            document_name=document_name
        )

    except Exception:
        logger.exception(
            "Ingestion gagal untuk dokumen %s dengan ID %s.",
            document_name,
            document_id
        )
        raise

    total_characters = sum(
        len(page["text"]) for page in pages
    )

    logger.info(
        "Document ingestion berhasil: %s",
        document_name
    )

    return {
        "document_id": document_id,
        "document_name": document_name,
        "total_characters": total_characters,
        "total_chunks": len(chunks),
        "status": "success"
    }