import io
from pathlib import Path
from typing import Optional

def extract_text_from_file(filename: str, content_bytes: bytes) -> str:
    """
    Extract text content from uploaded files (PDF, DOCX, TXT, MD).
    """
    ext = Path(filename).suffix.lower()

    if ext in [".txt", ".md", ".json"]:
        return content_bytes.decode("utf-8", errors="ignore")

    elif ext == ".pdf":
        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(content_bytes))
            text_pages = [page.extract_text() or "" for page in reader.pages]
            return "\n\n".join(text_pages).strip()
        except Exception as e:
            return f"[Error parsing PDF: {str(e)}]"

    elif ext in [".docx", ".doc"]:
        try:
            import docx
            doc = docx.Document(io.BytesIO(content_bytes))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n\n".join(paragraphs).strip()
        except Exception as e:
            return f"[Error parsing DOCX: {str(e)}]"

    else:
        # Fallback raw string decode
        return content_bytes.decode("utf-8", errors="ignore")
