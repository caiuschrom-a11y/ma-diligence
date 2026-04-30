"""Index a deal data-room of PDFs / docs.

The data-room is operator-supplied: a folder of:
  - Financial statements
  - Cap tables
  - Customer contracts
  - Employment agreements
  - Patent filings
  - Insurance policies
  - Tax returns

We chunk each doc and store searchable chunks. v0 keyword search; v1
adds embedding-based retrieval.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path

from PyPDF2 import PdfReader


@dataclass
class DocChunk:
    doc_path: str
    page: int
    text: str


def extract_pdf_chunks(pdf_path: Path, *, chars_per_chunk: int = 2000) -> list[DocChunk]:
    chunks: list[DocChunk] = []
    try:
        reader = PdfReader(str(pdf_path))
    except Exception:
        return chunks
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            continue
        for offset in range(0, len(text), chars_per_chunk):
            chunks.append(DocChunk(
                doc_path=str(pdf_path),
                page=i,
                text=text[offset:offset + chars_per_chunk],
            ))
    return chunks


def index_dataroom(folder: Path) -> list[DocChunk]:
    chunks: list[DocChunk] = []
    for p in folder.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() == ".pdf":
            chunks.extend(extract_pdf_chunks(p))
        elif p.suffix.lower() in {".txt", ".md"}:
            text = p.read_text(encoding="utf-8", errors="ignore")
            for offset in range(0, len(text), 2000):
                chunks.append(DocChunk(doc_path=str(p), page=1, text=text[offset:offset + 2000]))
    return chunks


def save_index(chunks: list[DocChunk], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(asdict(c)) + "\n")


def load_index(path: Path) -> list[DocChunk]:
    out: list[DocChunk] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            out.append(DocChunk(**d))
    return out


def keyword_search(chunks: list[DocChunk], query: str, *, k: int = 8) -> list[DocChunk]:
    q_lower = query.lower()
    scored = []
    for c in chunks:
        text_lower = c.text.lower()
        # Simple keyword frequency
        score = sum(1 for word in q_lower.split() if len(word) > 3 and word in text_lower)
        if score > 0:
            scored.append((score, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:k]]
