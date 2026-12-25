# second-brain-rag

**Ask your Markdown notes a question in the terminal. Get an answer, plus the note sections it was given.**

[Run it](#run-it) · [Sources](#where-the-sources-come-from) · [What leaves your machine](#what-leaves-your-machine) · [Limits](#limits)

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="assets/how-it-works-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/how-it-works-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/how-it-works-dark.svg">
  <img alt="Notes are cut at headings, embedded by OpenAI and indexed locally. A question finds 6 chunks, and an OpenAI chat model answers from them." src="assets/how-it-works.svg">
</picture>
</p>

**A good fit** if you keep notes in Markdown and are comfortable in a terminal. **Not a fit** for confidential notes: their text is sent to OpenAI. The model is asked to answer in the language of your question.

## Run it

Needs Python 3.12 or newer, [uv](https://github.com/astral-sh/uv) (a Python package manager), git, and your own paid OpenAI API key.

```bash
git clone https://github.com/nguyentrungtamwork-hue/second-brain-rag.git
cd second-brain-rag
uv sync
cp .env.example .env
```

Open `.env` and set `OPENAI_API_KEY` to your key. Then index the sample notes and ask:

```bash
uv run python index.py sample_docs
uv run python hoi.py "How long did the best loaf stay in the fridge?"
```

`hoi` is Vietnamese for "ask". The first command reports 7 files and 23 chunks. The second prints an answer, then a list headed `Sources given to the model (6 chunks):`. The sample notes are invented or general explanations.

## What you get

One question the notes answer, and one they don't. Copied from a real run on 2026-12-25 with the default models, called through OpenRouter; [all seven questions](examples/sample-run.md) are in the repo.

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

The second answer is the reason to check: the model correctly says the notes don't cover it, but still adds a citation that points nowhere. The list below it is printed by the program. Its scores are low, but a low score alone proves nothing: in the same run, a Vietnamese question about an English note was answered correctly with a top score of 0.19.

## Use it on your own notes

```bash
uv run python index.py "path/to/your/notes"
uv run python hoi.py -k 8 "your question"
```

- `-k` sets how many chunks are sent to the chat model. The default is 6.
- Each run of `index.py` replaces the previous index, including the sample one.
- To avoid typing the folder each time, set `BRAIN_DIR` in `.env`.

## How it works

RAG (retrieval-augmented generation) means finding the relevant passages first, then asking a language model to answer from them.

1. **Cut.** Every `.md` file is cut at its headings. A section longer than 1,200 characters is cut again, with 150 characters of overlap.
2. **Embed.** OpenAI's `text-embedding-3-small` turns each chunk into a vector, a list of numbers that stands for its meaning.
3. **Store.** Vectors and text are saved in `.index/`. There is no database to install.
4. **Search.** Your question is embedded the same way. NumPy compares it with every chunk and keeps the 6 closest.
5. **Answer.** `gpt-6-luna` receives the question and those chunks, with instructions to use nothing else and to cite each point.

## Where the sources come from

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="assets/source-line-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/source-line-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/source-line-dark.svg">
  <img alt="The file path and headings above a passage become the source line that the program prints under the answer." src="assets/source-line.svg">
</picture>
</p>

An answer shows sources in two places, and they deserve different levels of trust:

| What you see | Who writes it | What it tells you |
|---|---|---|
| The list under the answer | The program | Which sections the model was given. Several chunks from one section appear as one line |
| `[source: ...]` inside the answer | The language model | What the model says it used. It can be wrong |
| "Not in the notes", or similar words | The language model | The model judged that the chunks don't cover the question |

The last two are instructions in a prompt. No code checks them. To verify a claim, open the listed note at that heading.

## What leaves your machine

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="assets/what-leaves-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/what-leaves-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/what-leaves-dark.svg">
  <img alt="Indexing sends every chunk of your notes to OpenAI. Asking sends your question, then the question with the 6 closest chunks." src="assets/what-leaves.svg">
</picture>
</p>

| When | Sent to OpenAI |
|---|---|
| Indexing, every run | The text of every chunk of every note, with its file path and headings |
| Asking | Your question, then your question again with the closest chunks, their paths and headings, and the program's fixed instructions |

- **On OpenAI's side:** its documentation says API data is not used for training unless you opt in, and that abuse-monitoring logs are kept for up to 30 days by default, or longer where the law or safety reasons require it ([data controls](https://developers.openai.com/api/docs/guides/your-data), read 2026-12-25).
- **If you use another provider:** setting `OPENAI_BASE_URL` in `.env` sends everything above to that address instead, for example OpenRouter. Its data rules then apply too, and it may need different model names in `EMBED_MODEL` and `CHAT_MODEL`.
- **On your disk:** `.index/` holds a plain-text copy of your notes. Git ignores it, along with `.env`. Delete the folder to remove the copy.
- **Folders that are skipped:** `.git`, `.obsidian`, `.claude`, `node_modules` and `.venv`. Everything else ending in `.md` is sent, so point the tool at a folder you are willing to share.

## Keys and cost

Both commands need `OPENAI_API_KEY`, and OpenAI bills your account. There is no mode that runs without a key yet.

| Step | Default model | List price per 1M tokens (2026-12-25) |
|---|---|---|
| Index and search | `text-embedding-3-small` | $0.02 |
| Answer | `gpt-6-luna` | $0.10 in, $0.50 out |

A token is a piece of a word. The answer model may think before it writes, and that thinking is billed as output. To use another model, set `CHAT_MODEL` in `.env`. In the recorded run, seven questions cost $0.0006 in total, about one US cent per 100 questions, at list prices and with short notes ([token counts](examples/sample-run.md)). Longer sections cost more. You can set a spending limit in your OpenAI account.

## Limits

- **It can still be wrong.** There is no similarity cut-off: the closest chunks are sent even when none of them is relevant. Check the listed notes.
- **Every index run starts over.** All notes are embedded and billed again, even if one line changed. Index when you have a batch of changes.
- **Accuracy has not been measured.** The recorded run is seven questions, asked once. The [automated tests](tests/test_core.py) cover cutting, searching and command options, not the quality of answers. Try a few questions you already know the answer to before you rely on it.

## What's in the repo

| Path | What it does |
|---|---|
| [`index.py`](index.py) | Builds the index from a folder of notes |
| [`hoi.py`](hoi.py) | Asks a question; holds the prompt |
| [`core.py`](core.py) | Cutting, embedding, storing and searching |
| [`sample_docs/`](sample_docs) | Seven short notes to try it with |
| [`examples/`](examples/sample-run.md) | One real run: questions, answers, tokens |
| [`tests/`](tests) | Tests that need no key: `uv run python -m unittest` |

Not built yet: a web page for asking from a phone, re-indexing only changed files, and a fully offline mode.

## Contributing

See [CONTRIBUTING](.github/CONTRIBUTING.md). Report security problems [privately](.github/SECURITY.md).

## License

[MIT](LICENSE)
