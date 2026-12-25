"""Tests that need no API key and no network. Run: uv run python -m unittest"""
import io
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # noqa: E402
import hoi  # noqa: E402


class Chunking(unittest.TestCase):
    def chunks(self, text, folder="."):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / folder
            root.mkdir(parents=True, exist_ok=True)
            (root / "note.md").write_text(text, encoding="utf-8")
            return core.build_chunks(root)

    def test_heading_path(self):
        found = self.chunks("# A\none\n## B\ntwo\n# C\nthree\n")
        self.assertEqual([c.heading for c in found], ["A", "A > B", "C"])

    def test_hash_inside_code_block_is_not_a_heading(self):
        for fence in ("```", "~~~", "````"):
            found = self.chunks(f"# Setup\n{fence}bash\n# install deps\nuv sync\n{fence}\ndone\n## Next\nx\n")
            self.assertEqual([c.heading for c in found], ["Setup", "Setup > Next"])
            self.assertIn("# install deps", found[0].text)

    def test_code_block_that_starts_on_a_list_line(self):
        for mark in ("-", "1."):
            found = self.chunks(f"# A\n{mark} ```bash\n  # comment\n  ```\n## B\nx\n## C\ny\n")
            self.assertEqual([c.heading for c in found], ["A", "A > B", "A > C"])

    def test_only_a_bare_fence_closes_a_code_block(self):
        found = self.chunks("# A\n```\n```python\n# comment\n```\n## B\nx\n")
        self.assertEqual([c.heading for c in found], ["A", "A > B"])

    def test_inline_backticks_do_not_open_a_code_block(self):
        found = self.chunks("# A\n```one line``` of code\n## B\nx\n")
        self.assertEqual([c.heading for c in found], ["A", "A > B"])

    def test_long_section_is_cut_with_overlap(self):
        parts = core._split_long("x" * 1000 + "y" * 1000)
        self.assertEqual([len(p) for p in parts], [1200, 950])
        self.assertEqual(parts[0][-150:], parts[1][:150])

    def test_skipped_folder_names_only_count_below_the_notes_folder(self):
        self.assertEqual(len(self.chunks("# A\nx", ".claude/notes")), 1)
        with tempfile.TemporaryDirectory() as tmp:
            hidden = pathlib.Path(tmp) / ".obsidian"
            hidden.mkdir()
            (hidden / "note.md").write_text("# A\nx", encoding="utf-8")
            self.assertEqual(core.build_chunks(pathlib.Path(tmp)), [])

    def test_sample_has_more_chunks_than_one_question_uses(self):
        self.assertGreater(len(core.build_chunks(ROOT / "sample_docs")), 12)


class Searching(unittest.TestCase):
    def test_closest_first(self):
        store = core.VectorStore(np.eye(3, dtype=np.float32), [{"n": 0}, {"n": 1}, {"n": 2}])
        with mock.patch.object(core, "embed_texts", return_value=np.array([[0.1, 0.9, 0.3]])):
            self.assertEqual([m["n"] for _, m in store.search("q", k=2)], [1, 2])


class CommandLine(unittest.TestCase):
    def run_main(self, *args, ask=None):
        """Run hoi.main() with stdout on an old Windows code page, as when redirected to a file."""
        raw = io.BytesIO()
        out = io.TextIOWrapper(raw, encoding="cp1252")
        with mock.patch.object(sys, "argv", ["hoi.py", *args]), mock.patch("sys.stderr"), \
                mock.patch.object(sys, "stdout", out), mock.patch.object(hoi, "ask", ask or mock.Mock()) as asked:
            try:
                code = hoi.main()
            except SystemExit as stop:
                code = stop.code
            out.flush()
        return code, asked, raw.getvalue().decode("utf-8")

    def test_bad_k_is_refused(self):
        for bad in ("zero", "0", "-1"):
            code, asked, _ = self.run_main("-k", bad, "question")
            self.assertEqual(code, 2)
            asked.assert_not_called()

    def test_good_k_is_passed_on(self):
        _, asked, _ = self.run_main("-k", "3", "two", "words")
        asked.assert_called_once_with("two words", k=3)

    def test_vietnamese_output_survives_an_old_code_page(self):
        code, _, text = self.run_main("q", ask=lambda *a, **k: print("Nguồn đã tra"))
        self.assertEqual((code, text.strip()), (0, "Nguồn đã tra"))


class Asking(unittest.TestCase):
    def test_model_gets_the_chunks_and_the_program_prints_their_sources(self):
        metas = [{"source": "a.md", "heading": "A", "text": "first text"},
                 {"source": "a.md", "heading": "A", "text": "second text"},
                 {"source": "b.md", "heading": "B", "text": "far away"}]
        store = core.VectorStore(np.array([[1, 0], [0.9, 0.1], [0, 1]], dtype=np.float32), metas)
        client = mock.Mock()
        client.chat.completions.create.return_value.choices = [mock.Mock(message=mock.Mock(content="the answer"))]
        out = io.StringIO()
        with mock.patch.object(core.VectorStore, "load", return_value=store), \
                mock.patch.object(core, "embed_texts", return_value=np.array([[1.0, 0.0]])), \
                mock.patch.object(core, "client", return_value=client), mock.patch.object(sys, "stdout", out):
            hoi.ask("the question", k=2)
        sent = client.chat.completions.create.call_args.kwargs["messages"][1]["content"]
        for part in ("first text", "second text", "the question"):
            self.assertIn(part, sent)
        self.assertNotIn("far away", sent)
        self.assertIn("the answer", out.getvalue())
        self.assertIn("Sources given to the model (2 chunks):", out.getvalue())
        self.assertEqual(out.getvalue().count("a.md · A"), 1)
        self.assertNotIn("b.md", out.getvalue())


if __name__ == "__main__":
    unittest.main()
