"""PDF document parser extracting text, sections, and structural cues."""

import io
import re
import logging
from typing import Dict, Any, List
from pypdf import PdfReader

logger = logging.getLogger("PDFParser")


def parse_pdf(file_bytes: bytes, filename: str = "document.pdf") -> Dict[str, Any]:
    """
    Extract text, metadata, page count, and structural sections from uploaded PDF.
    """
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        num_pages = len(reader.pages)
        raw_text_pages: List[str] = []

        for idx, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            raw_text_pages.append(text)

        full_text = "\n\n".join(raw_text_pages)

        # Basic metadata extraction
        meta = reader.metadata or {}
        title = meta.get("/Title")
        author = meta.get("/Author")

        # Heuristic title fallback from page 1 first lines
        if not title and raw_text_pages:
            lines = [l.strip() for l in raw_text_pages[0].split("\n") if l.strip()]
            if lines:
                title = lines[0]

        # Detect potential figure captions
        caption_matches = re.findall(r"(Figure\s+\d+[:\.\-][^\n]+)", full_text, re.IGNORECASE)
        table_matches = re.findall(r"(Table\s+\d+[:\.\-][^\n]+)", full_text, re.IGNORECASE)

        return {
            "filename": filename,
            "title": title or filename,
            "author": author,
            "num_pages": num_pages,
            "full_text": full_text,
            "captions": caption_matches[:10],
            "table_captions": table_matches[:10],
            "abstract": extract_abstract_from_text(full_text)
        }
    except Exception as e:
        logger.error(f"PDF parsing error for {filename}: {e}")
        return {
            "filename": filename,
            "title": filename,
            "num_pages": 0,
            "full_text": "",
            "captions": [],
            "table_captions": [],
            "abstract": None,
            "error": str(e)
        }


def extract_abstract_from_text(text: str) -> Optional[str]:
    """Locate abstract section in academic text."""
    match = re.search(r"\bAbstract[\s\.\:\-]+(.*?)(?=\b(?:Introduction|1[\.\s]|Background)\b)", text, re.IGNORECASE | re.DOTALL)
    if match:
        snippet = match.group(1).strip()
        if 50 < len(snippet) < 3000:
            return " ".join(snippet.split())
    return None
