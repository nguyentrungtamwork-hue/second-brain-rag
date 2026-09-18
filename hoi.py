"""Hỏi bộ não bằng ngôn ngữ tự nhiên — trả lời CÓ TRÍCH NGUỒN.

    uv run python hoi.py "cau hoi cua ban"
    uv run python hoi.py -k 8 "cau hoi"     (lay top-8 chunk)

Luồng: câu hỏi → embed → top-k chunk gần nhất (ChromaDB) → nhồi vào gpt-4o-mini
với luật "chỉ trả lời từ ngữ cảnh + trích nguồn". Không bịa.
"""
from __future__ import annotations

import sys

from openai import OpenAI

import core

SYSTEM = """Bạn là trợ lý tri thức cho "bộ não thứ 2" của Anh Tâm.
LUẬT:
- CHỈ trả lời dựa trên NGỮ CẢNH được cung cấp. Tuyệt đối không bịa.
- Sau mỗi ý, trích nguồn dạng [nguồn: <source> · <heading>].
- Nếu ngữ cảnh KHÔNG đủ để trả lời, nói thẳng: "Chưa có trong não" và gợi ý
  thêm câu hỏi vào CHUA-BIET-CAN-TIM. KHÔNG suy diễn ngoài ngữ cảnh.
- Trả lời tiếng Việt, ngắn gọn, đi thẳng."""


def ask(question: str, k: int = 6) -> None:
    col = core.get_collection()
    if col.count() == 0:
        raise SystemExit("[loi] Vector DB rong. Chay 'uv run python index.py' truoc.")

    res = col.query(query_texts=[question], n_results=k)
    docs = res["documents"][0]
    metas = res["metadatas"][0]

    context = "\n\n---\n\n".join(
        f"[{m['source']} · {m['heading']}]\n{d}" for d, m in zip(docs, metas)
    )
    client = OpenAI(api_key=core.require_key())
    resp = client.chat.completions.create(
        model=core.CHAT_MODEL,
        temperature=0.2,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user",
             "content": f"NGỮ CẢNH:\n{context}\n\nCÂU HỎI: {question}"},
        ],
    )
    print("\n" + resp.choices[0].message.content.strip() + "\n")
    print("— Nguồn đã tra (top-%d):" % k)
    seen = set()
    for m in metas:
        key = f"{m['source']} · {m['heading']}"
        if key not in seen:
            seen.add(key)
            print(f"  · {key}")


def main() -> int:
    args = sys.argv[1:]
    k = 6
    if args and args[0] == "-k":
        k = int(args[1])
        args = args[2:]
    if not args:
        raise SystemExit('Dung: uv run python hoi.py "cau hoi cua ban"')
    ask(" ".join(args), k=k)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
