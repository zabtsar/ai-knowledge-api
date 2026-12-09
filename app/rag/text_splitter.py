
from app.rag.pipeline_config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    CHUNK_SEPARATOR
)


def split_text(pages: list[dict]) -> list[dict]:
    """
    Memecah teks PDF menjadi beberapa chunk
    dengan tetap mempertahankan nomor halaman.
    """

    if not pages:
        return []

    chunks = []

    for page in pages:
        page_number = page["page_number"]
        text = page["text"]

        if not text or not text.strip():
            continue

        segments = text.split(CHUNK_SEPARATOR)
        current_chunk = ""

        for segment in segments:
            segment = segment.strip()

            if not segment:
                continue

            if len(current_chunk) + len(segment) + 1 <= CHUNK_SIZE:
                if current_chunk:
                    current_chunk += CHUNK_SEPARATOR

                current_chunk += segment

            else:
                if current_chunk:
                    chunks.append({
                        "text": current_chunk,
                        "page_number": page_number
                    })

                while len(segment) > CHUNK_SIZE:
                    chunks.append({
                        "text": segment[:CHUNK_SIZE],
                        "page_number": page_number
                    })

                    segment = segment[CHUNK_SIZE - CHUNK_OVERLAP:]

                current_chunk = segment

        if current_chunk:
            chunks.append({
                "text": current_chunk,
                "page_number": page_number
            })

    return chunks
