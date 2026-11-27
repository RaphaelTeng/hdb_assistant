"""Tiny RAG: chunks -> OpenAI embeddings -> numpy cosine search. No vector DB needed."""
import json
from pathlib import Path
import numpy as np
from utils.llm import embed

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "data" / "index.npz"
META = ROOT / "data" / "index_meta.json"


def chunk(text: str, size: int = 900, overlap: int = 150) -> list[str]:
    text, out, i = " ".join(text.split()), [], 0
    while i < len(text):
        out.append(text[i:i + size])
        i += size - overlap
    return out


def build_index(docs: list[dict]) -> int:
    """docs: [{'source': url, 'text': str}]"""
    chunks, meta = [], []
    for d in docs:
        for c in chunk(d["text"]):
            chunks.append(c)
            meta.append({"source": d["source"], "text": c})
    vecs = []
    for i in range(0, len(chunks), 64):
        vecs += embed(chunks[i:i + 64])
    arr = np.array(vecs, dtype="float32")
    arr /= np.linalg.norm(arr, axis=1, keepdims=True)
    np.savez_compressed(INDEX, v=arr)
    META.write_text(json.dumps(meta))
    return len(chunks)


def index_ready() -> bool:
    return INDEX.exists() and META.exists()


def retrieve(query: str, k: int = 5) -> list[dict]:
    v = np.load(INDEX)["v"]
    meta = json.loads(META.read_text())
    q = np.array(embed([query])[0], dtype="float32")
    q /= np.linalg.norm(q)
    top = np.argsort(-(v @ q))[:k]
    return [meta[i] for i in top]
