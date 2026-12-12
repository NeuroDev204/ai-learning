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
        self.files("visualizer.json", "index.html", "renderer.js", "a.test.js", "example.json", "export-svg.js")
        z = vi.build_zip(self.src, Path(self.tmp.name) / "demo.zip")
        with zipfile.ZipFile(z) as f:
            self.assertEqual(sorted(f.namelist()), ["demo/index.html", "demo/renderer.js", "demo/visualizer.json"])

    def test_build_zip_requires_manifest(self):
        self.files("index.html")
        with self.assertRaises(ValueError):
            vi.build_zip(self.src, Path(self.tmp.name) / "demo.zip")

    def test_build_zip_inlines_local_assets(self):
        # DeepTutor gửi asset với Cross-Origin-Resource-Policy: same-origin; iframe sandbox (origin rỗng) bị chặn tải file con.
        self.files("visualizer.json")
        (self.src / "s.css").write_text("body{color:red}")
        (self.src / "a.js").write_text("var t='</script>';")
        (self.src / "index.html").write_text('<link rel="stylesheet" href="s.css">\n<script src="a.js"></script>')
        z = vi.build_zip(self.src, Path(self.tmp.name) / "demo.zip")
        with zipfile.ZipFile(z) as f:
            html = f.read("demo/index.html").decode()
        self.assertIn("<style>body{color:red}</style>", html)
        self.assertIn("<script>var t='<\\/script>';</script>", html)
        self.assertNotIn('src="a.js"', html)
        self.assertNotIn('href="s.css"', html)

    def test_inline_assets_reads_shared(self):
        shared = Path(self.tmp.name) / "_shared"
        shared.mkdir()
        (shared / "p.js").write_text("var P=1;")
        html = vi.inline_assets(self.src, '<script src="../_shared/p.js"></script>')
        self.assertIn("<script>var P=1;</script>", html)

    def test_inline_assets_refuses_escape(self):
        with self.assertRaises(ValueError):
            vi.inline_assets(self.src, '<script src="../../secret.js"></script>')
        with self.assertRaises(ValueError):
            vi.inline_assets(self.src, '<script src="../other/a.js"></script>')

    def test_real_packages_have_valid_manifest(self):
        root = Path(__file__).resolve().parent.parent / "deeptutor" / "visualizers"
        for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_")):
            m = vi.read_manifest(d)
            self.assertEqual(m["id"], d.name)
            self.assertEqual(m["render_target"], "iframe")
            self.assertEqual(m["renderer_entry"], "index.html")
            self.assertEqual(m["payload_kind"], "json")
            self.assertFalse(m["payload_schema"].get("additionalProperties", True))
            self.assertLessEqual(len(m["prompt"]), 12000)


if __name__ == "__main__":
    unittest.main()
