
import logging
import time

from app.rag.astra_client import get_astra_database
from app.rag.embedding_client import embed_document

logger = logging.getLogger(__name__)

COLLECTION_NAME = "penelitian_db"

MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 2

def get_collection():
    """Mengambil collection Astra DB."""
    database = get_astra_database()
    return database.get_collection(COLLECTION_NAME)

def is_retryable_error(error: Exception) -> bool:
    """
    Memeriksa apakah error merupakan gangguan sementara
    Astra DB yang aman untuk dicoba kembali.

    Retry UNAVAILABLE_DATABASE hanya dilakukan jika
    Astra melaporkan bahwa tidak ada data yang tersimpan.
    """

    error_message = str(error).upper()

    unavailable_database = (
        "UNAVAILABLE_DATABASE" in error_message
    )

    zero_inserted = (
        "0 INSERTED IDS" in error_message
        or "0 INSERTED ID" in error_message
    )

    return unavailable_database and zero_inserted

def store_chunks(
    chunks: list[dict],
    document_id: str,
    document_name: str
):
    """
    Membuat embedding dan menyimpan chunks ke Astra DB.

    Setiap dokumen memiliki document_id unik.
    Dokumen dengan nama file yang sama tidak saling menimpa.

    Jika Astra DB mengalami UNAVAILABLE_DATABASE dan
    tidak ada data yang berhasil disimpan, proses akan
    dicoba kembali secara otomatis.
    """

    if not document_id:
        raise ValueError("Document ID tidak boleh kosong.")

    if not document_name:
        raise ValueError("Nama dokumen tidak boleh kosong.")

    if not chunks:
        raise ValueError("Chunks tidak boleh kosong.")

    collection = get_collection()
    documents = []

    logger.info(
        "Memproses %s chunks untuk dokumen %s",
        len(chunks),
        document_id
    )

    # 1. Membuat embedding dan metadata setiap chunk
    for index, chunk in enumerate(chunks):
        text = chunk["text"]
        page_number = chunk["page_number"]

        vector = embed_document(text)

        documents.append({
            "$vector": vector,
            "document_id": document_id,
            "document_name": document_name,
            "text": text,
            "chunk_index": index,
            "page_number": page_number
        })

    # 2. Menyimpan chunks dengan retry otomatis
    logger.info(
        "Menyimpan %s chunks ke Astra DB...",
        len(documents)
    )

    for attempt in range(MAX_RETRIES + 1):
        try:
            result = collection.insert_many(documents)

            logger.info(
                "Dokumen %s berhasil disimpan. Total chunks: %s",
                document_id,
                len(documents)
            )

            break

        except Exception as error:
            retryable = is_retryable_error(error)

            if not retryable or attempt >= MAX_RETRIES:
                logger.exception(
                    "Gagal menyimpan dokumen %s ke Astra DB.",
                    document_id
                )
                raise

            wait_time = INITIAL_RETRY_DELAY * (2 ** attempt)

            logger.warning(
                "Astra DB sedang tidak tersedia. "
                "Percobaan %s dari %s gagal. "
                "Mencoba kembali dalam %s detik. Error: %s",
                attempt + 1,
                MAX_RETRIES + 1,
                wait_time,
                error
            )

            time.sleep(wait_time)

    else:
        raise RuntimeError(
            "Gagal menyimpan dokumen ke Astra DB."
        )

    # 3. Verifikasi jumlah data
    try:
        total = collection.count_documents(
            {},
            upper_bound=10000
        )

        logger.info(
            "Total chunks dalam collection: %s",
            total
        )

    except Exception:
        # Penyimpanan sudah berhasil.
        # Kegagalan menghitung data tidak boleh
        # membuat upload dilaporkan gagal.
        logger.warning(
            "Dokumen berhasil disimpan, tetapi "
            "verifikasi jumlah chunks gagal.",
            exc_info=True
        )

    return result

def check_collection():
    """Memeriksa informasi collection Astra DB."""

    collection = get_collection()

    total = collection.count_documents(
        {},
        upper_bound=10000
    )

    logger.info("Collection: %s", COLLECTION_NAME)
    logger.info("Jumlah chunks: %s", total)

    sample = collection.find(
        {},
        limit=1
    )

    for document in sample:
        logger.debug("Contoh dokumen: %s", document)

def list_documents() -> list[dict]:
    """
    Mengambil daftar dokumen unik dari Astra DB.

    Beberapa chunks dengan document_id yang sama
    hanya ditampilkan sebagai satu dokumen.
    """

    collection = get_collection()

    results = collection.find(
        {},
        projection={
            "document_id": 1,
            "document_name": 1
        },
        limit=10000
    )

    documents = {}

    for item in results:
        document_id = item.get("document_id")
        document_name = item.get("document_name")

        # Dokumen lama tanpa document_id dilewati
        if not document_id:
            continue

        documents[document_id] = {
            "document_id": document_id,
            "document_name": document_name
        }

    document_list = list(documents.values())

    logger.info(
        "Berhasil mengambil %s dokumen dari knowledge base.",
        len(document_list)
    )

    return document_list