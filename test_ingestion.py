
from pathlib import Path
from app.rag.ingestion import ingest_document


def test_ingestion():
    pdf_path = Path("sample_documents/sample_jurnal.pdf")

    if not pdf_path.exists():
        print("File PDF tidak ditemukan:", pdf_path)
        return

    try:
        result = ingest_document(str(pdf_path))

        print("\n=== INGESTION RESULT ===")
        print("Document:", result["document_name"])
        print("Total characters:", result["total_characters"])
        print("Total chunks:", result["total_chunks"])
        print("Status:", result["status"])

    except Exception as error:
        print("Ingestion gagal:", error)


if __name__ == "__main__":
    test_ingestion()
