
import re
from typing import Tuple
from pathlib import Path

def _read_pdf(path: str) -> str:
    # Try PyMuPDF first
    try:
        import fitz  # PyMuPDF
        text_parts = []
        with fitz.open(path) as doc:
            for page in doc:
                text_parts.append(page.get_text())
        text = "\n".join(text_parts)
        if text.strip():
            return text
    except Exception:
        pass
    # Fallback: pdfminer
    try:
        from pdfminer.high_level import extract_text
        return extract_text(path) or ""
    except Exception:
        return ""

def _read_docx(path: str) -> str:
    try:
        import docx2txt
        return docx2txt.process(path) or ""
    except Exception:
        return ""

def _read_txt(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""

def read_any(path: str) -> Tuple[str, str]:
    """
    Returns (text, ext) where ext in {'pdf','docx','txt','other'}
    """
    p = Path(path)
    ext = p.suffix.lower().lstrip(".")
    if ext == "pdf":
        return _read_pdf(str(p)), "pdf"
    if ext in ("docx", "doc"):
        return _read_docx(str(p)), "docx"
    if ext in ("txt", "md"):
        return _read_txt(str(p)), "txt"
    # Try best-effort text
    try:
        txt = p.read_text(encoding="utf-8", errors="ignore")
        return txt, "other"
    except Exception:
        return "", "other"
