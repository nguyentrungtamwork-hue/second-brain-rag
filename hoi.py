"""Hỏi bộ não bằng ngôn ngữ tự nhiên — trả lời CÓ TRÍCH NGUỒN.

    uv run python hoi.py "cau hoi cua ban"
    uv run python hoi.py -k 8 "cau hoi"

Luồng: câu hỏi → embed → top-k chunk gần nhất (cosine) → đưa vào CHAT_MODEL
với luật "chỉ trả lời từ ngữ cảnh + trích nguồn". Không bịa.
"""
from __future__ import annotations

import sys

import core

SYSTEM = """You answer questions about the user's own Markdown notes.
RULES:
- Use ONLY the CONTEXT you are given. Never add outside knowledge.
- After each point, cite its source as [source: <source> · <heading>].
- If the CONTEXT does not answer the question, say plainly that it is not in the
  notes. Do NOT guess.
- Answer in the language of the QUESTION. Be brief and direct."""


def ask(question: str, k: int = 6) -> None:
    store = core.VectorStore.load()
    hits = store.search(question, k=k)

    context = "\n\n---\n\n".join(
        f"[{m['source']} · {m['heading']}]\n{m['text']}" for _, m in hits
    )
    resp = core.client().chat.completions.create(
        model=core.CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user",
             "content": f"CONTEXT:\n{context}\n\nQUESTION: {question}"},
        ],
    )
    print("\n" + resp.choices[0].message.content.strip() + "\n")
    print(f"Sources given to the model ({len(hits)} chunks):")
    seen = set()
    for score, m in hits:
        key = f"{m['source']} · {m['heading']}"
        if key not in seen:
            seen.add(key)
            print(f"  · {key}   (cosine {score:.2f})")


def main() -> int:
    args = sys.argv[1:]
    k = 6
    if args and args[0] == "-k":
        k, args = int(args[1]), args[2:]
    if not args:
        raise SystemExit('Usage: uv run python hoi.py "your question"')
    ask(" ".join(args), k=k)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
