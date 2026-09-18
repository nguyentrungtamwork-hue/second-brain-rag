# Retrieval-Augmented Generation (RAG)

## What it is
RAG is a pattern for answering questions over your own documents. Instead of asking a
language model to answer from memory, you first **retrieve** the most relevant passages from
a document store, then ask the model to answer **using only those passages**. This grounds
the answer in real sources and cuts down on hallucination.

## The pipeline
1. **Chunk** documents into passages small enough to embed and retrieve precisely.
2. **Embed** each chunk into a vector that captures its meaning.
3. **Store** the vectors in a vector database.
4. **Retrieve** the top-k chunks most similar to the question's embedding.
5. **Generate** an answer from those chunks with a language model.

## Why cite sources
Citations make an answer **auditable**: the reader can verify each claim against the exact
document and section it came from. A knowledge assistant that cites sources is trustworthy;
one that cannot is just a confident guesser. A good RAG system also says "not found" when the
retrieved context does not contain the answer, rather than inventing one.
