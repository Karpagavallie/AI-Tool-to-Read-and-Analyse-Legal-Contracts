"""
utils/document_loader.py

Document Upload Module — extracts raw text from contract files.
Supports PDF, DOCX, and plain text, matching the tech stack (PyPDF2, python-docx).
"""

import io
from PyPDF2 import PdfReader
import docx


def load_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    text = []
    for page in reader.pages:
        content = page.extract_text()
        if content:
            text.append(content)
    return "\n".join(text)


def load_docx(file_bytes: bytes) -> str:
    document = docx.Document(io.BytesIO(file_bytes))
    return "\n".join(p.text for p in document.paragraphs if p.text.strip())


def load_txt(file_bytes: bytes) -> str:
    return file_bytes.decode("utf-8", errors="ignore")


def load_document(filename: str, file_bytes: bytes) -> str:
    """
    Dispatches to the right parser based on file extension.
    Raises ValueError for unsupported formats.
    """
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return load_pdf(file_bytes)
    elif lower.endswith(".docx"):
        return load_docx(file_bytes)
    elif lower.endswith(".txt"):
        return load_txt(file_bytes)
    else:
        raise ValueError(f"Unsupported file format: {filename}")
