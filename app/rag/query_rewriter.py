
import logging

from app.rag.answer_generator import client
from app.rag.pipeline_config import LLM_MODEL


logger = logging.getLogger(__name__)


def rewrite_question(
    question: str,
    history: str = ""
) -> str:

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    question = question.strip()

    if not history or not history.strip():
        return question

    prompt = f"""
Kamu bertugas mengubah pertanyaan lanjutan menjadi
pertanyaan mandiri berdasarkan riwayat percakapan.

Aturan:
1. Pertahankan maksud asli pertanyaan pengguna.
2. Gunakan riwayat untuk memahami kata seperti
   "itu", "tersebut", "di dalamnya", dan "bagaimana".
3. Jangan menjawab pertanyaan.
4. Jangan menambahkan informasi yang tidak ada dalam riwayat.
5. Jika pertanyaan sudah jelas dan mandiri, pertahankan.
6. Berikan hanya satu pertanyaan hasil revisi.
7. Jangan memberikan penjelasan tambahan.

CONVERSATION HISTORY:
{history}

FOLLOW-UP QUESTION:
{question}

STANDALONE QUESTION:
"""

    try:
        response = client.models.generate_content(
            model=LLM_MODEL,
            contents=prompt,
            config={
                "temperature": 0.0
            }
        )

        if not response.text:
            logger.warning(
                "Query rewriting menghasilkan respons kosong. "
                "Menggunakan pertanyaan asli."
            )
            return question

        rewritten_question = response.text.strip()

        if not rewritten_question:
            logger.warning(
                "Hasil query rewriting kosong. "
                "Menggunakan pertanyaan asli."
            )
            return question

        return rewritten_question

    except Exception:
        logger.exception(
            "Query rewriting gagal. Menggunakan pertanyaan asli."
        )

        return question
