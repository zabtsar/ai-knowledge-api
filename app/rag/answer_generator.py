
import os

from dotenv import load_dotenv
from google import genai

from app.rag.pipeline_config import (
    LLM_MODEL,
    LLM_TEMPERATURE
)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY belum diatur di file .env")

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_answer(
    question: str,
    context: str,
    history: str = ""
) -> str:

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    if not context or not context.strip():
        return "Maaf, saya tidak menemukan informasi yang relevan dalam dokumen."

    if not history:
        history = "Belum ada riwayat percakapan sebelumnya."

    prompt = f"""
Kamu adalah AI assistant yang bertugas menjawab pertanyaan
berdasarkan dokumen yang diberikan.

Gunakan hanya informasi dari CONTEXT untuk menjawab pertanyaan.
Jangan mengarang informasi yang tidak terdapat dalam dokumen.

Gunakan CONVERSATION HISTORY untuk memahami konteks
pertanyaan lanjutan dari pengguna.

Jika pertanyaan merujuk pada percakapan sebelumnya,
gunakan riwayat tersebut untuk memahami maksud pertanyaan.

Namun, jawaban faktual tetap harus didukung oleh CONTEXT.
Jika informasi tidak ditemukan dalam CONTEXT,
katakan bahwa informasi tersebut tidak tersedia dalam dokumen.

CONVERSATION HISTORY:
{history}

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""

    response = client.models.generate_content(
        model=LLM_MODEL,
        contents=prompt,
        config={
            "temperature": LLM_TEMPERATURE
        }
    )

    if not response.text:
        return "Maaf, belum ada jawaban yang dapat dihasilkan."

    return response.text.strip()
