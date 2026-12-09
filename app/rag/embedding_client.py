
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from typing import Optional

from app.rag.pipeline_config import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSIONS,
    DOC_TASK_TYPE,
    QUERY_TASK_TYPE
)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY belum diatur di file .env")

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_embedding(text: str, task_type: Optional[str] = None) -> list[float]:
    """
    Mengubah teks menjadi vector embedding menggunakan Gemini.
    """

    if not text or not text.strip():
        raise ValueError("Teks tidak boleh kosong.")

    config = types.EmbedContentConfig(
        output_dimensionality=EMBEDDING_DIMENSIONS,
        task_type=task_type
    )

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=config
    )

    return response.embeddings[0].values


def embed_document(text: str) -> list[float]:
    """Membuat embedding untuk dokumen."""
    return generate_embedding(text, DOC_TASK_TYPE)


def embed_query(text: str) -> list[float]:
    """Membuat embedding untuk pertanyaan pengguna."""
    return generate_embedding(text, QUERY_TASK_TYPE)
