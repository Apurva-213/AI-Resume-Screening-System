"""Extract text from PDF and DOCX resume files."""

from io import BytesIO
from pathlib import Path

import pdfplumber
from docx import Document


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Extract text from supported document bytes.

    Scanned/image-only PDFs need OCR and will generally return little/no text.
    """
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        pages = []
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                pages.append(page.extract_text() or "")
        return "\n".join(pages).strip()
    if suffix == ".docx":
        document = Document(BytesIO(file_bytes))
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        for table in document.tables:
            for row in table.rows:
                paragraphs.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(paragraphs).strip()
    raise ValueError("Unsupported file type. Please upload a PDF or DOCX file.")
