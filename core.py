"""Core RAG: đọc Markdown → chunk theo heading → embed (OpenAI) → ChromaDB.

Thiết kế:
- Chunk theo heading Markdown, GIỮ breadcrumb (H1 > H2 > H3) để TRÍCH NGUỒN chuẩn.
- Embed bằng OpenAI (KHÔNG dùng embedder onnx mặc định của Chroma — máy này onnx hay lỗi).
- Vector store: ChromaDB nhúng, lưu 1 thư mục local (không cần server).
"""
from __future__ import annotations

import hashlib
import os
import pathlib
import re
from dataclasses import dataclass

import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

load_dotenv()

EMBED_MODEL = os.environ.get("EMBED_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.environ.get("CHAT_MODEL", "gpt-4o-mini")
BRAIN_DIR = pathlib.Path(
    os.environ.get(
        "BRAIN_DIR",
        r"C:\Users\Admin\Documents\ANH TAM DEP TRAI\HE-THONG-AI",
    )
)
CHROMA_DIR = os.environ.get(
    "CHROMA_DIR", str(pathlib.Path(__file__).parent / ".chroma")
)
COLLECTION = "bo-nao"
SKIP_DIRS = {".git", ".obsidian", ".claude", "node_modules", ".venv"}


def require_key() -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit(
            "[loi] Chua co OPENAI_API_KEY. Copy .env.example -> .env roi dan khoa vao."
        )
    return key


@dataclass
class Chunk:
    id: str
    text: str
    source: str   # đường dẫn tương đối (vd BO-NAO/BAI-HOC-CHUNG.md)
    heading: str  # breadcrumb H1 > H2 > H3


def _split_long(text: str, max_chars: int = 1200, overlap: int = 150) -> list[str]:
    """Cắt nhỏ đoạn quá dài, chồng lấn nhẹ để không đứt ý giữa chừng."""
    if len(text) <= max_chars:
        return [text]
    out, start = [], 0
    while start < len(text):
        out.append(text[start:start + max_chars])
        start += max_chars - overlap
    return out


def chunk_markdown(path: pathlib.Path, root: pathlib.Path) -> list[Chunk]:
    """Cắt 1 file .md thành các chunk theo heading, kèm breadcrumb làm nguồn."""
    rel = str(path.relative_to(root)).replace("\\", "/")
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    stack: list[tuple[int, str]] = []
    buf: list[str] = []
    chunks: list[Chunk] = []

    def crumb() -> str:
        return " > ".join(t for _, t in stack) if stack else rel

    def flush() -> None:
        body = "\n".join(buf).strip()
        buf.clear()
        if not body:
            return
        bc = crumb()
        for i, piece in enumerate(_split_long(body)):
            cid = hashlib.md5(f"{rel}|{bc}|{i}".encode()).hexdigest()[:16]
            text = f"[{rel} · {bc}]\n{piece}"
            chunks.append(Chunk(cid, text, rel, bc))

    for ln in lines:
        m = re.match(r"^(#{1,6})\s+(.*)$", ln)
        if m:
            flush()
            level = len(m.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, m.group(2).strip()))
        else:
            buf.append(ln)
    flush()
    return chunks


def iter_markdown(root: pathlib.Path):
    for p in sorted(root.rglob("*.md")):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        yield p


def build_chunks(root: pathlib.Path) -> list[Chunk]:
    out: list[Chunk] = []
    for p in iter_markdown(root):
        out.extend(chunk_markdown(p, root))
    return out


def get_collection():
    """Collection Chroma dùng OpenAI embeddings (né onnx)."""
    ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=require_key(), model_name=EMBED_MODEL
    )
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    return client.get_or_create_collection(
        name=COLLECTION,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )
