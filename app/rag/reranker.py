
import os
import json

from dotenv import load_dotenv
from google import genai

from app.rag.retrieval_config import (
    RERANK_MODEL,
    RERANK_TEMPERATURE,
    RERANK_TOP_N,
    RERANK_SCORE_THRESHOLD
)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY belum diatur di file .env")

client = genai.Client(api_key=GEMINI_API_KEY)

def rerank_documents(
    question: str,
    documents: list[dict]
) -> list[dict]:

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    if not documents:
        return []

    candidates = []

    for index, document in enumerate(documents):
        candidates.append({
            "index": index,
            "text": document.get("text", "")
        })

    prompt = f"""
Kamu adalah sistem penilai relevansi dokumen.

Tugas:
Nilai seberapa relevan setiap dokumen terhadap pertanyaan pengguna.

Gunakan skala:
- 1.0 = Sangat relevan
- 0.8 = Relevan
- 0.5 = Cukup relevan
- 0.2 = Kurang relevan
- 0.0 = Tidak relevan

Jangan menilai berdasarkan kemiripan kata saja.
Perhatikan kesesuaian makna dan informasi.

QUESTION:
{question}

DOCUMENTS:
{json.dumps(candidates, ensure_ascii=False)}

Berikan hasil dalam format JSON berikut:
{{
    "results": [
        {{
            "index": 0,
            "score": 0.95
        }}
    ]
}}

Sertakan semua index yang diberikan.
Jangan menambahkan penjelasan di luar JSON.
"""

    response = client.models.generate_content(
        model=RERANK_MODEL,
        contents=prompt,
        config={
            "temperature": RERANK_TEMPERATURE,
            "response_mime_type": "application/json"
        }
    )

    if not response.text:
        raise ValueError("Gemini tidak memberikan hasil reranking.")

    try:
        result = json.loads(response.text)
        scores = result["results"]

        print("\n========== GEMINI RERANKER DEBUG ==========")
        print("Raw Gemini response:", response.text)
        print("Rerank threshold:", RERANK_SCORE_THRESHOLD)

        for item in scores:
            print(
                "Index:", item.get("index"),
                "| Score:", item.get("score")
            )
            
    except (json.JSONDecodeError, KeyError, TypeError):
        raise ValueError("Format hasil reranking Gemini tidak valid.")

    reranked_documents = []
    processed_indexes = set()

    for item in scores:
        index = item.get("index")
        score = item.get("score")

        if not isinstance(index, int):
            continue

        if index < 0 or index >= len(documents):
            continue

        if index in processed_indexes:
            continue

        if not isinstance(score, (int, float)):
            continue

        if not 0 <= score <= 1:
            continue

        document = documents[index].copy()
        document["rerank_score"] = float(score)

        reranked_documents.append(document)
        processed_indexes.add(index)

        reranked_documents.sort(
        key=lambda document: document["rerank_score"],
        reverse=True
    )

    # Filter dokumen berdasarkan skor minimum
    reranked_documents = [
        document
        for document in reranked_documents
        if document["rerank_score"] >= RERANK_SCORE_THRESHOLD
    ]

    return reranked_documents[:RERANK_TOP_N]