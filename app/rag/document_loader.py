
from pypdf import PdfReader


def extract_text_from_pdf(file_path: str) -> list[dict]:
    """
    Membaca teks PDF beserta nomor halamannya.
    """

    reader = PdfReader(file_path)

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text and text.strip():
            extracted_pages.append({
                "page_number": page_number,
                "text": text.strip()
            })

    return extracted_pages
