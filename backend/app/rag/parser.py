"""
Document Parser for RAGForge.
Extracts clean text segments from PDF, DOCX, TXT, Markdown, CSV, and JSON while retaining page metadata.
"""

from pathlib import Path
from typing import List, Optional
import json
import pandas as pd
from pydantic import BaseModel


class ParsedSegment(BaseModel):
    content: str
    page_number: Optional[int] = None
    section: Optional[str] = None


class DocumentParser:
    @staticmethod
    def parse(file_path: str) -> List[ParsedSegment]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        suffix = path.suffix.lower()

        if suffix == ".pdf":
            return DocumentParser._parse_pdf(path)
        elif suffix == ".docx":
            return DocumentParser._parse_docx(path)
        elif suffix in (".txt", ".md"):
            return DocumentParser._parse_text(path)
        elif suffix == ".csv":
            return DocumentParser._parse_csv(path)
        elif suffix == ".json":
            return DocumentParser._parse_json(path)
        else:
            raise ValueError(f"Unsupported file format for RAGForge: {suffix}")

    @staticmethod
    def _parse_pdf(path: Path) -> List[ParsedSegment]:
        import pypdf
        segments = []
        reader = pypdf.PdfReader(str(path))
        for idx, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            cleaned = " ".join(text.split())
            if cleaned:
                segments.append(ParsedSegment(content=cleaned, page_number=idx))
        return segments

    @staticmethod
    def _parse_docx(path: Path) -> List[ParsedSegment]:
        import docx
        doc = docx.Document(str(path))
        segments = []
        current_section = None
        for p in doc.paragraphs:
            text = p.text.strip()
            if not text:
                continue
            if p.style.name.startswith("Heading"):
                current_section = text
            segments.append(ParsedSegment(content=text, page_number=1, section=current_section))
        return segments

    @staticmethod
    def _parse_text(path: Path) -> List[ParsedSegment]:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        return [ParsedSegment(content=p, page_number=1) for p in paragraphs]

    @staticmethod
    def _parse_csv(path: Path) -> List[ParsedSegment]:
        df = pd.read_csv(path, nrows=500)
        segments = []
        for idx, row in df.iterrows():
            row_str = " | ".join(f"{col}: {val}" for col, val in row.items())
            segments.append(ParsedSegment(content=row_str, page_number=1, section=f"Row {idx+1}"))
        return segments

    @staticmethod
    def _parse_json(path: Path) -> List[ParsedSegment]:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        segments = []
        if isinstance(data, list):
            for idx, item in enumerate(data):
                segments.append(ParsedSegment(content=json.dumps(item), page_number=1, section=f"Item {idx+1}"))
        elif isinstance(data, dict):
            for k, v in data.items():
                segments.append(ParsedSegment(content=f"{k}: {json.dumps(v)}", page_number=1, section=k))
        return segments
