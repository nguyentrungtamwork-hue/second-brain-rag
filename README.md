# bo-nao-rag — Ask your Markdown "second brain" in plain language

A small, production-minded **Retrieval-Augmented Generation (RAG)** engine that turns a
folder of Markdown notes into a question-answering assistant **with exact source
citations**. Built for my personal knowledge base ("bộ não thứ 2"), but it works on any
Markdown corpus.

> Ask *"what did I learn about running many AI agents in parallel?"* and get a grounded
> answer plus the exact note and heading it came from — never a hallucination.

## Why this exists
Notes pile up faster than you can reread them. Full-text search finds *strings*; this finds
*answers*. The design goal is **trustworthy retrieval**: every claim is traceable to a
`file · heading`, and if the answer isn't in the notes, the assistant says so instead of
guessing.

## Architecture
```mermaid
flowchart LR
    A[Markdown notes] -->|split by heading<br/>keep breadcrumb| B[Chunks]
    B -->|OpenAI embeddings| C[(NumPy cosine index<br/>local, on-disk)]
    Q[Question] -->|embed| C
    C -->|top-k similar chunks| D[gpt-4o-mini<br/>answer only from context]
    D --> E[Answer + citations<br/>file · heading]
```

- **Heading-aware chunking** — notes are split on Markdown headings and each chunk carries a
  breadcrumb (`H1 > H2 > H3`). That breadcrumb *is* the citation, so sources are precise.
- **Embeddings** — OpenAI `text-embedding-3-small` (cheap, strong multilingual incl.
  Vietnamese). A custom embedding function keeps ChromaDB from loading its default ONNX model.
- **Vector store** — a from-scratch cosine-similarity index over **NumPy**, persisted to a
  local folder. Transparent and dependency-light; swap in ChromaDB / FAISS / LanceDB when the
  corpus outgrows in-memory search.
- **Answering** — `gpt-4o-mini` with a strict prompt: answer *only* from retrieved context,
  cite every point, and admit when the notes don't cover it.

## Tech stack
Python 3.12 · [uv](https://github.com/astral-sh/uv) · OpenAI API · NumPy · python-dotenv

## Quickstart
```bash
uv sync                       # install deps
cp .env.example .env          # then paste your OpenAI key into .env

# index the bundled demo notes (no private data needed)
uv run python index.py sample_docs

# ask
uv run python hoi.py "What is RAG and why cite sources?"
```
Point it at your own notes by setting `BRAIN_DIR` in `.env` (or `python index.py <folder>`).

## Example

![Cited answers — and a grounded "not found" when the notes don't cover the question](docs/demo.svg)

```
$ uv run python hoi.py "cách chạy nhiều agent song song?"

Dùng git worktree: mỗi agent một thư mục + nhánh riêng nên không đè file nhau,
xong test rồi mới gộp tuần tự [nguồn: KHO-TRI-THUC/tu-nguoi-khac/opencode-swarm-git-worktree.md · ...].

— Nguồn đã tra (top-6):
  · KHO-TRI-THUC/tu-nguoi-khac/opencode-swarm-git-worktree.md · Kỹ thuật cốt lõi
  · ...
```

## Design decisions worth explaining
- **Citations over cleverness.** The breadcrumb-as-citation makes answers auditable — the
  feature I care about most in a knowledge tool.
- **Grounded or silent.** The prompt forbids answering outside the retrieved context, so the
  system fails loudly ("not in my notes") instead of confidently making things up.
- **Privacy by separation.** This *code* is public; the *notes* stay private — the corpus is
  read from `BRAIN_DIR` and never committed (`.chroma/` and `.env` are git-ignored).
- **No hidden native deps.** Embeddings go through the OpenAI API, so there's no local model
  download and no ONNX runtime to crash on.

## Roadmap
- [x] **Phase 1** — CLI RAG with cited answers *(this repo)*
- [ ] **Phase 2** — Streamlit web UI, ask from your phone
- [ ] **Phase 3** — incremental re-index (only changed files)
- [ ] **Phase 4** — fully offline option (local embeddings + LLM)

## Project layout
```
core.py    chunking · embeddings · NumPy cosine vector store
index.py   build the vector index from a notes folder
hoi.py     ask a question, get a cited answer
sample_docs/  runnable demo notes (so anyone can try it)
```

## License
Released under the [MIT License](LICENSE).
