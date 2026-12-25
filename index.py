"""Nạp bộ não vào vector store.

    uv run python index.py [thư_mục]     (mặc định: BRAIN_DIR trong .env)

Cắt .md theo heading → embed OpenAI → lưu chỉ mục cosine (NumPy) ra .index/.
GĐ1 dựng lại toàn bộ mỗi lần (đủ nhanh cho kho nhỏ).
"""
from __future__ import annotations

import pathlib
import sys
import time

import core


def main() -> int:
    folder = sys.argv[1] if len(sys.argv) > 1 else core.BRAIN_DIR
    if not folder:
        raise SystemExit("[error] No notes folder. Run: uv run python index.py <folder>, or set BRAIN_DIR in .env.")
    root = pathlib.Path(folder)
    if not root.exists():
        raise SystemExit(f"[loi] Khong thay thu muc: {root}")

    print(f"[index] Doc Markdown tu: {root}")
    chunks = core.build_chunks(root)
    if not chunks:
        raise SystemExit("[loi] Khong co chunk nao (thu muc rong?).")
    files = len({c.source for c in chunks})
    print(f"[index] {files} file -> {len(chunks)} chunk. Dang embed (OpenAI)...")

    t0 = time.time()
    store = core.VectorStore.build(chunks)
    store.save()
    print(f"[index] XONG sau {time.time() - t0:.1f}s. "
          f"Chi muc: {len(store)} chunk, {store.matrix.shape[1]} chieu.")
    print(f"[index] Luu tai: {core.INDEX_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
