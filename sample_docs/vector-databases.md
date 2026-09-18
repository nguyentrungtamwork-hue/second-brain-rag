# Vector databases

## The idea
A vector database stores **embeddings** — lists of numbers that represent the meaning of text
— and finds the ones closest to a query embedding. "Closest" is measured with a similarity
metric such as **cosine similarity**. This is what makes semantic search possible: you can
find passages that *mean* the same thing even when they share no keywords.

## Chunking matters
Retrieval quality depends heavily on how documents are split. Chunks that are too large dilute
the signal; chunks that are too small lose context. Splitting on **headings** keeps each chunk
about one topic and lets you attach a breadcrumb (section path) that doubles as a citation.

## Common choices
- **ChromaDB** — embedded, stores to a local folder, no server to run. Great for small and
  medium corpora and for prototyping.
- **LanceDB, FAISS, pgvector** — alternatives that trade simplicity for scale or SQL
  integration.
