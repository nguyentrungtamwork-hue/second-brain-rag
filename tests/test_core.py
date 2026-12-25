"""Tests that need no API key and no network. Run: uv run python -m unittest"""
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
    def test_bad_k_is_refused(self):
        for bad in ([], ["zero"], ["0"], ["-1"]):
            with mock.patch.object(sys, "argv", ["hoi.py", "-k", *bad]), mock.patch("sys.stderr"):
                with mock.patch.object(sys, "stdout"), self.assertRaises(SystemExit) as stop:
                    hoi.main()
                self.assertEqual(stop.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
