"""Search the knowledge base (Project 7's chunking + BM25 baseline). No embedding model: CI-friendly.
If Chroma beat BM25 clearly in your Project 7 Q2, swap the index class and note it in an ADR."""
import re
from dataclasses import dataclass
from pathlib import Path

from rank_bm25 import BM25Okapi


@dataclass(frozen=True)
class Chunk:
    id: str          # e.g. "metric:on_time_rate", "table:order_items", "glossary:gmv"
    kind: str
    title: str
    text: str


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")


def split_on_headings(markdown: str, level: int = 2) -> list[tuple[str, str]]:
    marker = "#" * level + " "
    parts = re.split(rf"(?m)^{re.escape(marker)}", markdown)
    return [(p.partition("\n")[0].strip(), p.partition("\n")[2].strip()) for p in parts[1:]]


def load_chunks(docs_dir: Path) -> list[Chunk]:
    chunks = []
    for kind in ("tables", "metrics"):
        for f in sorted((docs_dir / kind).glob("*.md")):
            chunks.append(Chunk(f"{kind[:-1]}:{f.stem}", kind[:-1], f.stem, f.read_text(encoding="utf-8")))
    glossary = docs_dir / "glossary.md"
    if glossary.exists():
        for heading, body in split_on_headings(glossary.read_text(encoding="utf-8")):
            chunks.append(Chunk(f"glossary:{slugify(heading)}", "glossary", heading, f"## {heading}\n{body}"))
    return chunks


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_]+", text.lower())


class DocIndex:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.bm25 = BM25Okapi([_tokens(c.text) for c in chunks])

    def search(self, query: str, k: int = 4) -> list[Chunk]:
        scores = self.bm25.get_scores(_tokens(query))
        ranked = sorted(zip(self.chunks, scores), key=lambda t: t[1], reverse=True)
        return [c for c, s in ranked[:k] if s > 0]
