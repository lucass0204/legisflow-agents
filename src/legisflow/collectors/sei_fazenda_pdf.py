"""Extrator de PDFs públicos do SEI com checagem de OCR."""
import io
import pdfplumber
from legisflow.normalizer import dehyphenate, fix_encoding


def extract_pdf_text(raw_bytes: bytes) -> tuple[str, bool]:
    pages_text: list[str] = []
    with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text(layout=True) or ""
            pages_text.append(dehyphenate(fix_encoding(text)))
    joined = "\n\n".join(pages_text).strip()
    avg_chars = len(joined) / max(1, len(pages_text))
    needs_ocr = avg_chars < 80
    return joined, needs_ocr