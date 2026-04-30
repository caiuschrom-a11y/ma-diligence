"""Answer due-diligence questions over the indexed data-room."""

from __future__ import annotations

import os

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from .dataroom import DocChunk, keyword_search

# IMPORTANT: This product is for confidential M&A diligence. Like
# hipaa-doc-intake, we hard-code local-only LLM endpoints.
LOCAL_BASE_URL = os.environ.get("MA_LOCAL_LLM_URL", "http://localhost:11434/v1")
DEFAULT_MODEL = "qwen3-30b"

if not (LOCAL_BASE_URL.startswith("http://localhost") or
        LOCAL_BASE_URL.startswith("http://127.0.0.1") or
        LOCAL_BASE_URL.startswith("http://10.") or
        LOCAL_BASE_URL.startswith("http://192.168.")):
    raise RuntimeError(
        f"REFUSING TO RUN: MA_LOCAL_LLM_URL must be local. "
        f"Got {LOCAL_BASE_URL!r}. Deal-room contents must NOT leave the deal team."
    )


SYSTEM_PROMPT = """You answer M&A due-diligence questions using the provided
data-room excerpts as ground truth.

Rules:
- ONLY use the excerpts.
- Cite the document filename + page for every claim.
- If the answer isn't in the excerpts, state that explicitly. Do not guess.
- Output: plain prose paragraphs + an inline list of cites at the end:
  [doc.pdf p.5, master.pdf p.12]
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def answer_question(*, question: str, chunks: list[DocChunk], k: int = 8) -> str:
    hits = keyword_search(chunks, question, k=k)
    if not hits:
        return "(no excerpts in the data-room match this question)"
    context = "\n\n".join(
        f"### {Path(c.doc_path).name}, p.{c.page}\n{c.text}" for c in hits
    )
    c = OpenAI(base_url=LOCAL_BASE_URL, api_key="local")
    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Question: {question}\n\nExcerpts:\n{context}"},
        ],
        max_tokens=2000, temperature=0.1,
    )
    return (resp.choices[0].message.content or "").strip()


from pathlib import Path  # noqa: E402  (path used in template above)
