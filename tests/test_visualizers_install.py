import sys, tempfile, unittest, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import visualizers_install as vi


class BuildZipTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.src = Path(self.tmp.name) / "demo"
        self.src.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def files(self, *names):
        for n in names:
            (self.src / n).write_text("x")

    def test_build_zip_excludes_tests(self):
        self.files("visualizer.json", "index.html", "renderer.js", "a.test.js", "example.json")
        z = vi.build_zip(self.src, Path(self.tmp.name) / "demo.zip")
        with zipfile.ZipFile(z) as f:
            self.assertEqual(sorted(f.namelist()), ["demo/index.html", "demo/renderer.js", "demo/visualizer.json"])

    def test_build_zip_requires_manifest(self):
        self.files("index.html")
        with self.assertRaises(ValueError):
            vi.build_zip(self.src, Path(self.tmp.name) / "demo.zip")

    def test_real_packages_have_valid_manifest(self):
        root = Path(__file__).resolve().parent.parent / "deeptutor" / "visualizers"
        for d in sorted(p for p in root.iterdir() if p.is_dir()):
            m = vi.read_manifest(d)
            self.assertEqual(m["id"], d.name)
            self.assertEqual(m["render_target"], "iframe")
            self.assertEqual(m["renderer_entry"], "index.html")
            self.assertEqual(m["payload_kind"], "json")
            self.assertFalse(m["payload_schema"].get("additionalProperties", True))
            self.assertLessEqual(len(m["prompt"]), 12000)


if __name__ == "__main__":
    unittest.main()
