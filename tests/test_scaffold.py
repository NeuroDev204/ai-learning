import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import scaffold

FILES = ["bai-giang.md", "ghi-chu.md", "on-tap.md", "nhat-ky-chat.md"]


class ScaffoldTests(unittest.TestCase):
    def test_creates_all_files(self):
        with tempfile.TemporaryDirectory() as t:
            d = scaffold.scaffold("00-a/01-x", Path(t))
            self.assertEqual(d, Path(t) / "lessons" / "00-a" / "01-x")
            for f in FILES:
                self.assertTrue((d / f).is_file(), f)
            self.assertTrue((d / "code" / ".gitkeep").is_file())
            self.assertIn("upstream/phases/00-a/01-x", (d / "bai-giang.md").read_text(encoding="utf-8"))

    def test_rejects_bad_ids(self):
        with tempfile.TemporaryDirectory() as t:
            for bad in ["../../escape", "a", "a/b/c", "/abs/x", ""]:
                with self.assertRaises(ValueError, msg=bad):
                    scaffold.scaffold(bad, Path(t))

    def test_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            d = scaffold.scaffold("00-a/01-x", Path(t))
            (d / "ghi-chu.md").write_text("mine", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                scaffold.scaffold("00-a/01-x", Path(t))
            self.assertEqual((d / "ghi-chu.md").read_text(encoding="utf-8"), "mine")


if __name__ == "__main__":
    unittest.main()
