"""
Resume parsing module for PDF, DOCX, and TXT files.
"""

from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_text_from_pdf(path):
    """Extract text from PDF file."""
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_text_from_docx(path):
    """Extract text from DOCX file."""
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text_from_txt(path):
    """Extract text from TXT file."""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_resume_text(path):
    """Load text from resume file based on extension."""
    path = Path(path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(path)
    elif ext == ".docx":
        return extract_text_from_docx(path)
    elif ext == ".txt":
        return extract_text_from_txt(path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
