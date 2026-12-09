
from app.rag.embedding_client import embed_document, embed_query


def test_embedding():
    sample_text = (
        "Artificial Intelligence adalah teknologi "
        "yang memungkinkan komputer melakukan tugas "
        "yang biasanya membutuhkan kecerdasan manusia."
    )

    try:
        # Menguji embedding dokumen
        document_vector = embed_document(sample_text)

        # Menguji embedding pertanyaan
        query_vector = embed_query(
            "Apa itu Artificial Intelligence?"
        )

        print("Embedding berhasil dibuat!")
        print("Dimensi dokumen:", len(document_vector))
        print("Dimensi pertanyaan:", len(query_vector))

        print("Contoh 5 angka pertama:", document_vector[:5])

    except Exception as error:
        print("Gagal membuat embedding.")
        print("Error:", error)


if __name__ == "__main__":
    test_embedding()
