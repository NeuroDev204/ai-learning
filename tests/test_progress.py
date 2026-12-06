import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import progress


def make_tree(root: Path, tree: dict):
    for phase, lessons in tree.items():
        for lesson in lessons:
            (root / "phases" / phase / lesson).mkdir(parents=True)
        (root / "phases" / phase / "README.md").write_text("x")
    (root / "phases" / "README.md").write_text("x")


class ProgressTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.up = Path(self.tmp.name)
        make_tree(self.up, {"00-a": ["01-x", "02-y"], "01-b": ["01-x"]})

    def tearDown(self):
        self.tmp.cleanup()

    def test_ids_unique_when_numbers_repeat(self):
        ids = progress.list_lessons(self.up)
        self.assertEqual(ids, ["00-a/01-x", "00-a/02-y", "01-b/01-x"])
        self.assertEqual(len(ids), len(set(ids)))

    def test_ignores_non_directories(self):
        self.assertNotIn("00-a/README.md", progress.list_lessons(self.up))

    def test_regen_keeps_done_when_new_lesson_inserted(self):
        text = progress.render(progress.list_lessons(self.up), {"00-a/01-x"})
        (self.up / "phases" / "00-a" / "01-new").mkdir()
        done = progress.parse_done(text)
        text2 = progress.render(progress.list_lessons(self.up), done)
        self.assertIn("- [x] 00-a/01-x", text2)
        self.assertIn("- [ ] 00-a/01-new", text2)

    def test_next_lesson_is_first_unchecked(self):
        text = progress.render(progress.list_lessons(self.up), {"00-a/01-x"})
        self.assertEqual(progress.next_lesson(text), "00-a/02-y")
        self.assertTrue(text.startswith("Bài hiện tại: 00-a/02-y"))

    def test_all_done(self):
        ids = progress.list_lessons(self.up)
        text = progress.render(ids, set(ids))
        self.assertIsNone(progress.next_lesson(text))
        self.assertTrue(text.startswith("Bài hiện tại: hoàn thành"))

    def test_skipped_is_kept_and_not_next(self):
        ids = progress.list_lessons(self.up)
        text = progress.render(ids, {"00-a/01-x"}, {"00-a/02-y"})
        self.assertIn("- [-] 00-a/02-y", text)
        self.assertEqual(progress.next_lesson(text), "01-b/01-x")
        self.assertEqual(progress.parse_skipped(text), {"00-a/02-y"})
        self.assertEqual(progress.parse_done(text), {"00-a/01-x"})

    def test_skip_prefix_skips_only_undone(self):
        p = Path(self.tmp.name) / "P.md"
        progress.mark_done(self.up, p, "00-a/01-x")
        text = progress.skip(self.up, p, "00-a/")
        self.assertEqual(progress.parse_done(text), {"00-a/01-x"})
        self.assertEqual(progress.parse_skipped(text), {"00-a/02-y"})
        with self.assertRaises(ValueError):
            progress.skip(self.up, p, "zzz")

    def test_done_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            progress.mark_done(self.up, Path(self.tmp.name) / "P.md", "nope/nope")


if __name__ == "__main__":
    unittest.main()
