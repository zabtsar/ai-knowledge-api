import json
import re
import os

from dotenv import load_dotenv
from google import genai

from app.rag.pipeline_config import LLM_MODEL


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY belum diatur.")

client = genai.Client(api_key=GEMINI_API_KEY)


def evaluate_answer_quality(
    question: str,
    answer: str,
    context: str
) -> dict:
    """
    Menilai Answer Relevancy dan Faithfulness
    menggunakan Gemini sebagai evaluator.
    """

    prompt = f"""
Kamu adalah evaluator untuk sistem Retrieval-Augmented Generation (RAG).

Tugasmu adalah menilai kualitas jawaban berdasarkan pertanyaan
dan konteks dokumen yang diberikan.

Berikan dua penilaian:

1. answer_relevancy:
   - Nilai 1.0 jika jawaban sepenuhnya menjawab pertanyaan.
   - Nilai 0.5 jika jawaban hanya menjawab sebagian.
   - Nilai 0.0 jika jawaban tidak relevan.

2. faithfulness:
   - Nilai 1.0 jika seluruh informasi dalam jawaban didukung konteks.
   - Nilai 0.5 jika sebagian informasi didukung konteks.
   - Nilai 0.0 jika informasi tidak didukung konteks atau bertentangan.

Jangan menggunakan pengetahuan dari luar konteks.
Nilai berdasarkan bukti yang tersedia.

PERTANYAAN:
{question}

KONTEKS DOKUMEN:
{context}

JAWABAN:
{answer}

Berikan hasil hanya dalam format JSON berikut:

{{
    "answer_relevancy": 0.0,
    "answer_relevancy_reason": "Alasan penilaian",
    "faithfulness": 0.0,
    "faithfulness_reason": "Alasan penilaian"
}}
"""

    response = client.models.generate_content(
        model=LLM_MODEL,
        contents=prompt
    )

    response_text = response.text.strip()

    # Mengambil JSON dari respons Gemini
    response_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response_text,
        flags=re.IGNORECASE
    ).strip()

    result = json.loads(response_text)

    # Validasi skor
    for metric in ["answer_relevancy", "faithfulness"]:
        score = result[metric]

        if not isinstance(score, (int, float)):
            raise ValueError(f"Skor {metric} harus berupa angka.")

        if not 0.0 <= score <= 1.0:
            raise ValueError(f"Skor {metric} harus antara 0 dan 1.")

    return result
