"""Core RAG: đọc Markdown → chunk theo heading → embed (OpenAI) → tìm cosine.

Vector store là một chỉ mục cosine-similarity **thuần NumPy** (lưu ra file local):
đơn giản, minh bạch, không phụ thuộc thư viện native. Với kho nhỏ/vừa là quá đủ;
có thể thay bằng ChromaDB/FAISS/LanceDB khi cần scale (xem README).
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
from dataclasses import dataclass

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

EMBED_MODEL = os.environ.get("EMBED_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.environ.get("CHAT_MODEL", "gpt-6-luna")
BRAIN_DIR = os.environ.get("BRAIN_DIR", "")
INDEX_DIR = pathlib.Path(
    os.environ.get("INDEX_DIR", str(pathlib.Path(__file__).parent / ".index"))
)
SKIP_DIRS = {".git", ".obsidian", ".claude", "node_modules", ".venv"}

_EMB_PATH = INDEX_DIR / "embeddings.npy"
_META_PATH = INDEX_DIR / "chunks.json"


def require_key() -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit(
            "[error] OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return key


def client() -> OpenAI:
    return OpenAI(api_key=require_key())


# ---------- Chunking ----------
@dataclass
class Chunk:
    id: str
    text: str
    source: str   # đường dẫn tương đối, vd BO-NAO/BAI-HOC-CHUNG.md
    heading: str  # breadcrumb H1 > H2 > H3


def _split_long(text: str, max_chars: int = 1200, overlap: int = 150) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    out, start = [], 0
    while start < len(text):
        out.append(text[start:start + max_chars])
        start += max_chars - overlap
    return out


def chunk_markdown(path: pathlib.Path, root: pathlib.Path) -> list[Chunk]:
    """Cắt 1 file .md theo heading, kèm breadcrumb làm nguồn trích dẫn."""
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
            chunks.append(Chunk(cid, f"[{rel} · {bc}]\n{piece}", rel, bc))

    fence = ""  # dấu mở khối mã đang đọc; trong khối mã, "# ..." không phải tiêu đề
    for ln in lines:
        f = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", ln)
        if f and not fence and not (f[1][0] == "`" and "`" in f[2]):
            fence = f[1]
        elif f and fence and f[1].startswith(fence) and not f[2].strip():
            fence = ""
        m = None if fence else re.match(r"^(#{1,6})\s+(.*)$", ln)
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
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        yield p


def build_chunks(root: pathlib.Path) -> list[Chunk]:
    out: list[Chunk] = []
    for p in iter_markdown(root):
        out.extend(chunk_markdown(p, root))
    return out


# ---------- Embeddings ----------
def embed_texts(texts: list[str], batch: int = 100) -> np.ndarray:
    """Embed danh sách text bằng OpenAI, trả về ma trận (N, d) float32."""
    oa = client()
    vectors: list[list[float]] = []
    for i in range(0, len(texts), batch):
        resp = oa.embeddings.create(model=EMBED_MODEL, input=texts[i:i + batch])
        vectors.extend(d.embedding for d in resp.data)
    arr = np.asarray(vectors, dtype=np.float32)
    # chuẩn hoá về vector đơn vị → cosine = tích vô hướng
    arr /= np.linalg.norm(arr, axis=1, keepdims=True) + 1e-9
    return arr


# ---------- Vector store (NumPy, lưu file) ----------
class VectorStore:
    def __init__(self, matrix: np.ndarray, metas: list[dict]):
        self.matrix = matrix          # (N, d), đã chuẩn hoá đơn vị
        self.metas = metas            # [{source, heading, text}]

    @classmethod
    def build(cls, chunks: list[Chunk]) -> "VectorStore":
        matrix = embed_texts([c.text for c in chunks])
        metas = [{"source": c.source, "heading": c.heading, "text": c.text}
                 for c in chunks]
        return cls(matrix, metas)

    def save(self) -> None:
        INDEX_DIR.mkdir(parents=True, exist_ok=True)
        np.save(_EMB_PATH, self.matrix)
        _META_PATH.write_text(
            json.dumps(self.metas, ensure_ascii=False), encoding="utf-8"
        )

    @classmethod
    def load(cls) -> "VectorStore":
        if not _EMB_PATH.exists():
            raise SystemExit("[error] No index yet. Run 'uv run python index.py <folder>' first.")
        matrix = np.load(_EMB_PATH)
        metas = json.loads(_META_PATH.read_text(encoding="utf-8"))
        return cls(matrix, metas)

    def __len__(self) -> int:
        return len(self.metas)

    def search(self, query: str, k: int = 6) -> list[tuple[float, dict]]:
        q = embed_texts([query])[0]              # (d,), đã chuẩn hoá
        sims = self.matrix @ q                   # cosine với mọi chunk
        top = np.argsort(-sims)[:k]
        return [(float(sims[i]), self.metas[i]) for i in top]
