"""Nạp bộ não vào Vector DB.

    uv run python index.py [thư_mục]     (mặc định: BRAIN_DIR trong .env / core.py)

Cắt .md theo heading → embed OpenAI → lưu ChromaDB. GĐ1 dựng lại toàn bộ mỗi lần
(đủ nhanh cho kho nhỏ); cập nhật tăng dần để GĐ3.
"""
from __future__ import annotations

import pathlib
import sys
import time

import core


def main() -> int:
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else core.BRAIN_DIR
    if not root.exists():
        raise SystemExit(f"[loi] Khong thay thu muc: {root}")

    print(f"[index] Doc Markdown tu: {root}")
    chunks = core.build_chunks(root)
    files = len({c.source for c in chunks})
    if not chunks:
        raise SystemExit("[loi] Khong co chunk nao (thu muc rong?).")
    print(f"[index] {files} file -> {len(chunks)} chunk. Bat dau embed + luu...")

    col = core.get_collection()
    # GĐ1: làm sạch rồi nạp lại từ đầu cho chắc.
    try:
        col._client.delete_collection(core.COLLECTION)
    except Exception:
        pass
    col = core.get_collection()

    t0 = time.time()
    B = 100  # batch: OpenAI embed nhiều text/lần + Chroma add theo lô
    for i in range(0, len(chunks), B):
        lot = chunks[i:i + B]
        col.add(
            ids=[c.id for c in lot],
            documents=[c.text for c in lot],
            metadatas=[{"source": c.source, "heading": c.heading} for c in lot],
        )
        print(f"  ...{min(i + B, len(chunks))}/{len(chunks)}")
    dt = time.time() - t0
    print(f"[index] XONG. {len(chunks)} chunk vao ChromaDB ({dt:.1f}s).")
    print(f"[index] Luu tai: {core.CHROMA_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
