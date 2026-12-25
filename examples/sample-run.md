# One real run on the sample notes

Recorded on 2026-12-25 with `gpt-6-luna` and `text-embedding-3-small`, called through OpenRouter, on Windows 10. A small script called the same two programs to record the tokens. The output is copied as printed, except that the folder path in the first block is shortened. Times cover the API calls only, not program start-up. Your wording, scores and times will differ.

Seven questions, asked once each. Together they cost $0.0006, worked out from the token counts below and list prices ($0.02 per 1M tokens for embedding, $0.10 in and $0.50 out for answers). This shows that the tool runs. It is too small to say how often it is right.

To repeat it, run each command below. The notes in [`sample_docs/`](../sample_docs) are invented or general explanations.

## Index the notes

```text
$ uv run python index.py sample_docs
[index] Reading Markdown from: sample_docs
[index] 7 files -> 23 chunks. Embedding with OpenAI...
[index] Done in 4.1s. Index: 23 chunks, 1536 dimensions.
[index] Saved to: ...\.index
```

Tokens: 1189 in, 0 out. Time waiting for the API: 4.1 s.

## How long did the best loaf stay in the fridge?

The answer is in the note.

```text
$ uv run python hoi.py "How long did the best loaf stay in the fridge?"

The best loaf stayed in the fridge for 14 hours. [source: sourdough-log.md · Sourdough log > Country loaf, third attempt]

Sources given to the model (6 chunks):
  · sourdough-log.md · Sourdough log > Country loaf, third attempt   (cosine 0.53)
  · sourdough-log.md · Sourdough log > Baking times   (cosine 0.44)
  · sourdough-log.md · Sourdough log > What went wrong before   (cosine 0.41)
  · sourdough-log.md · Sourdough log   (cosine 0.34)
  · home-server.md · Home server > Backups   (cosine 0.19)
  · reading-notes.md · Reading notes > Weekly review   (cosine 0.17)
```

Tokens: 484 in, 36 out. Time waiting for the API: 2.0 s.

## Why does the photo library look empty after a power cut?

The answer is in the note.

```text
$ uv run python hoi.py "Why does the photo library look empty after a power cut?"

The storage service may not have started before the photo service, so the photo library appears empty. Start storage first, wait until the disk is mounted, then start photos. [source: home-server.md · Home server > Restart after a power cut]

Sources given to the model (6 chunks):
  · home-server.md · Home server > Restart after a power cut   (cosine 0.61)
  · home-server.md · Home server > Backups   (cosine 0.39)
  · trip-planning.md · Trip planning > Packing for the mountains   (cosine 0.21)
  · home-server.md · Home server   (cosine 0.20)
  · reading-notes.md · Reading notes > Weekly review   (cosine 0.16)
  · sourdough-log.md · Sourdough log > What went wrong before   (cosine 0.15)
```

Tokens: 481 in, 54 out. Time waiting for the API: 1.6 s.

## What should I pack for the mountains?

The answer is in the note.

```text
$ uv run python hoi.py "What should I pack for the mountains?"

Pack a rain jacket, two pairs of wool socks, a head torch, and a paper map. The phone lost signal for most of day two. [source: trip-planning.md · Trip planning > Packing for the mountains]

Sources given to the model (6 chunks):
  · trip-planning.md · Trip planning > Packing for the mountains   (cosine 0.62)
  · trip-planning.md · Trip planning > Train or car   (cosine 0.28)
  · trip-planning.md · Trip planning   (cosine 0.23)
  · python-notes.md · Python notes > Virtual environments   (cosine 0.13)
  · sourdough-log.md · Sourdough log > Country loaf, third attempt   (cosine 0.12)
  · home-server.md · Home server > Restart after a power cut   (cosine 0.10)
```

Tokens: 494 in, 50 out. Time waiting for the API: 1.6 s.

## Why should an answer cite its sources?

The answer is in the note.

```text
$ uv run python hoi.py "Why should an answer cite its sources?"

Citing sources makes an answer auditable: readers can check each claim against the document and section it came from. It also helps make a knowledge assistant trustworthy. [source: what-is-rag.md · Retrieval-Augmented Generation (RAG) > Why cite sources]

Sources given to the model (6 chunks):
  · what-is-rag.md · Retrieval-Augmented Generation (RAG) > Why cite sources   (cosine 0.64)
  · what-is-rag.md · Retrieval-Augmented Generation (RAG) > What it is   (cosine 0.31)
  · reading-notes.md · Reading notes > How I take notes   (cosine 0.26)
  · what-is-rag.md · Retrieval-Augmented Generation (RAG) > The pipeline   (cosine 0.22)
  · vector-databases.md · Vector databases > Chunking matters   (cosine 0.20)
  · reading-notes.md · Reading notes   (cosine 0.20)
```

Tokens: 636 in, 58 out. Time waiting for the API: 1.6 s.

## Bản sao lưu ảnh chạy lúc nào?

A Vietnamese question about an English note. The answer is in the note.

```text
$ uv run python hoi.py "Bản sao lưu ảnh chạy lúc nào?"

Ảnh được sao lưu vào ổ đĩa ngoài lúc 02:00 mỗi Chủ nhật. [source: home-server.md · Home server > Backups]

Sources given to the model (6 chunks):
  · home-server.md · Home server > Backups   (cosine 0.19)
  · trip-planning.md · Trip planning > Train or car   (cosine 0.16)
  · vector-databases.md · Vector databases > Common choices   (cosine 0.13)
  · home-server.md · Home server > Restart after a power cut   (cosine 0.11)
  · vector-databases.md · Vector databases > Chunking matters   (cosine 0.10)
  · sourdough-log.md · Sourdough log > Baking times   (cosine 0.10)
```

Tokens: 582 in, 37 out. Time waiting for the API: 1.6 s.

## When is the electricity bill due?

The notes do not cover this, and the model says so. It also adds an empty citation that points nowhere.

```text
$ uv run python hoi.py "When is the electricity bill due?"

The electricity bill due date is not in the notes. [source: none · not found]

Sources given to the model (6 chunks):
  · reading-notes.md · Reading notes > Weekly review   (cosine 0.12)
  · home-server.md · Home server > Restart after a power cut   (cosine 0.09)
  · sourdough-log.md · Sourdough log > Baking times   (cosine 0.08)
  · trip-planning.md · Trip planning > Packing for the mountains   (cosine 0.08)
  · home-server.md · Home server > Backups   (cosine 0.06)
  · what-is-rag.md · Retrieval-Augmented Generation (RAG) > Why cite sources   (cosine 0.06)
```

Tokens: 554 in, 23 out. Time waiting for the API: 1.5 s.

## Who won the 2018 World Cup?

The notes do not cover this. The model says so instead of answering from general knowledge.

```text
$ uv run python hoi.py "Who won the 2018 World Cup?"

That information is not in the notes.

Sources given to the model (6 chunks):
  · sourdough-log.md · Sourdough log > Country loaf, third attempt   (cosine 0.13)
  · vector-databases.md · Vector databases > Common choices   (cosine 0.09)
  · what-is-rag.md · Retrieval-Augmented Generation (RAG) > The pipeline   (cosine 0.08)
  · vector-databases.md · Vector databases > The idea   (cosine 0.07)
  · home-server.md · Home server > Backups   (cosine 0.07)
  · what-is-rag.md · Retrieval-Augmented Generation (RAG) > What it is   (cosine 0.07)
```

Tokens: 679 in, 179 out, of which 165 were spent thinking. Time waiting for the API: 2.8 s.
