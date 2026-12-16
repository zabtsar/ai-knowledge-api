
import os
import json
import time
import logging

from dotenv import load_dotenv
from google import genai

from app.rag.retrieval_config import (
    RERANK_MODEL,
    RERANK_TEMPERATURE,
    RERANK_TOP_N,
    RERANK_SCORE_THRESHOLD
)


logger = logging.getLogger(__name__)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY belum diatur di file .env")

client = genai.Client(api_key=GEMINI_API_KEY)

MAX_RETRIES = 3
RETRY_DELAY = 2
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def is_retryable_error(error: Exception) -> bool:
    status_code = getattr(error, "status_code", None)

    if status_code in RETRYABLE_STATUS_CODES:
        return True

    error_message = str(error).lower()

    return any(
        str(code) in error_message
        for code in RETRYABLE_STATUS_CODES
    )


def fallback_reranking(documents: list[dict]) -> list[dict]:
    """Fallback menggunakan similarity Astra DB."""

    fallback_documents = []

    for document in documents:
        document_copy = document.copy()

        try:
            similarity = float(document_copy.get("similarity", 0))
        except (TypeError, ValueError):
            similarity = 0.0

        similarity = max(0.0, min(1.0, similarity))

        document_copy["rerank_score"] = similarity
        document_copy["rerank_method"] = "fallback"

        fallback_documents.append(document_copy)

    fallback_documents.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    fallback_documents = [
        item for item in fallback_documents
        if item["rerank_score"] >= RERANK_SCORE_THRESHOLD
    ]

    logger.info(
        "Fallback reranking menggunakan Astra DB similarity. "
        "Jumlah hasil: %d",
        len(fallback_documents)
    )

    return fallback_documents[:RERANK_TOP_N]


def rerank_documents(
    question: str,
    documents: list[dict]
) -> list[dict]:

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    if not documents:
        return []

    candidates = [
        {
            "index": index,
            "text": document.get("text", "")
        }
        for index, document in enumerate(documents)
    ]

    prompt = f"""
Kamu adalah sistem penilai relevansi dokumen.

Nilai relevansi setiap dokumen terhadap pertanyaan pengguna.

Skala:
- 1.0 = Sangat relevan
- 0.8 = Relevan
- 0.5 = Cukup relevan
- 0.2 = Kurang relevan
- 0.0 = Tidak relevan

Nilai berdasarkan kesesuaian makna dan informasi,
bukan hanya kemiripan kata.

QUESTION:
{question}

DOCUMENTS:
{json.dumps(candidates, ensure_ascii=False)}

Kembalikan JSON dengan format:
{{
    "results": [
        {{"index": 0, "score": 0.95}}
    ]
}}

Sertakan semua index yang diberikan.
Jangan menambahkan penjelasan di luar JSON.
"""

    response = None

    # ==========================================
    # 1. GEMINI RERANKING DENGAN RETRY
    # ==========================================

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(
                "Gemini reranking attempt %d/%d",
                attempt,
                MAX_RETRIES
            )

            response = client.models.generate_content(
                model=RERANK_MODEL,
                contents=prompt,
                config={
                    "temperature": RERANK_TEMPERATURE,
                    "response_mime_type": "application/json"
                }
            )

            break

        except Exception as error:
            logger.warning(
                "Gemini reranker gagal pada percobaan %d/%d: %s",
                attempt,
                MAX_RETRIES,
                error
            )

            if not is_retryable_error(error):
                logger.warning(
                    "Error tidak dapat di-retry. "
                    "Menggunakan fallback reranking."
                )
                return fallback_reranking(documents)

            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY * attempt)

    # ==========================================
    # 2. VALIDASI RESPONS GEMINI
    # ==========================================

    if response is None or not response.text:
        logger.warning(
            "Respons Gemini kosong. Menggunakan fallback reranking."
        )
        return fallback_reranking(documents)

    try:
        result = json.loads(response.text)
        scores = result["results"]

        if not isinstance(scores, list):
            raise ValueError("Results harus berupa list.")

        score_map = {}

        for item in scores:
            if not isinstance(item, dict):
                raise ValueError("Format item tidak valid.")

            index = item.get("index")
            score = item.get("score")

            if (
                not isinstance(index, int)
                or isinstance(index, bool)
                or index < 0
                or index >= len(documents)
            ):
                raise ValueError("Index tidak valid.")

            if index in score_map:
                raise ValueError("Index duplikat.")

            if (
                not isinstance(score, (int, float))
                or isinstance(score, bool)
                or not 0 <= score <= 1
            ):
                raise ValueError("Skor tidak valid.")

            score_map[index] = float(score)

        # Jika ada index yang tidak dinilai Gemini,
        # gunakan fallback untuk seluruh kandidat.
        if len(score_map) != len(documents):
            raise ValueError("Skor Gemini tidak lengkap.")

    except (
        json.JSONDecodeError,
        KeyError,
        TypeError,
        ValueError
    ) as error:

        logger.warning(
            "Respons Gemini tidak valid: %s. "
            "Menggunakan fallback reranking.",
            error
        )

        return fallback_reranking(documents)

    # ==========================================
    # 3. SUSUN HASIL RERANKING GEMINI
    # ==========================================

    reranked_documents = []

    for index, document in enumerate(documents):
        document_copy = document.copy()
        document_copy["rerank_score"] = score_map[index]
        document_copy["rerank_method"] = "gemini"

        reranked_documents.append(document_copy)

    reranked_documents.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    reranked_documents = [
        item for item in reranked_documents
        if item["rerank_score"] >= RERANK_SCORE_THRESHOLD
    ]

    logger.info(
        "Gemini reranking berhasil. Jumlah hasil: %d",
        len(reranked_documents)
    )

    return reranked_documents[:RERANK_TOP_N]
