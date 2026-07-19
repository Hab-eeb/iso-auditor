from io import BytesIO
from typing import Tuple
from pypdf import PdfReader


def extract_text_from_pdf(file_bytes: bytes) -> Tuple[str, int]:
    """
    Extract text from a PDF and return:
    - full extracted text
    - page count
    """
    reader = PdfReader(BytesIO(file_bytes))
    page_count = len(reader.pages)

    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        if page_text.strip():
            text_parts.append(page_text.strip())

    full_text = "\n\n".join(text_parts)
    return full_text, page_count


def build_text_preview(text: str, max_chars: int = 1200) -> str:
    """
    Return a trimmed preview of extracted text.
    """
    cleaned = " ".join(text.split())
    return cleaned[:max_chars]