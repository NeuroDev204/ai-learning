import os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ghi_chu_gemini as g
import progress

LID = "00-a/01-x"


class GhiChuTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.up = self.root / "upstream"
        (self.up / "phases" / "00-a" / "01-x").mkdir(parents=True)
        self.prog = self.root / "PROGRESS.md"
        progress.regen(self.up, self.prog)
        self.chat = self.root / "chat.md"
        self.chat.write_text("## User\n\nentropy là gì?\n\n## Assistant\n\nđộ bất định", encoding="utf-8")
        self.calls = []

    def tearDown(self):
        self.tmp.cleanup()

    def fake(self, prompt, key, model):
        self.calls.append(prompt)
        return {"bai_giang": "# Bài giảng\nG", "ghi_chu": "# Ghi chú\nA", "on_tap": "# Ôn tập\nB"}

    def run_(self, call=None):
        return g.run(LID, self.chat, self.root, self.up, self.prog, call=call or self.fake, key="k", model="m", today="2026-12-10")

    def lesson(self):
        return self.root / "lessons" / LID

    def test_writes_four_files_and_marks_done(self):
        d = self.run_()
        self.assertIn("G", (d / "bai-giang.md").read_text(encoding="utf-8"))
        self.assertIn("A", (d / "ghi-chu.md").read_text(encoding="utf-8"))
        self.assertIn("B", (d / "on-tap.md").read_text(encoding="utf-8"))
        self.assertIn("entropy là gì?", (d / "nhat-ky-chat.md").read_text(encoding="utf-8"))
        self.assertIn("- [x] 00-a/01-x", self.prog.read_text(encoding="utf-8"))

    def test_scaffolds_missing_lesson(self):
        self.assertFalse(self.lesson().exists())
        self.run_()
        self.assertTrue((self.lesson() / "code").is_dir())

    def test_lesson_dir_with_only_hinh_gets_all_files(self):
        (self.lesson() / "hinh").mkdir(parents=True)
        d = self.run_()
        self.assertIn("G", (d / "bai-giang.md").read_text(encoding="utf-8"))
        self.assertTrue((d / "code" / ".gitkeep").is_file())

    def test_refuses_when_bai_giang_exists(self):
        self.lesson().mkdir(parents=True)
        (self.lesson() / "bai-giang.md").write_text("1\n2\n3\n4\n5\n", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            self.run_()
        self.assertEqual(len(self.calls), 0)

    def test_refuses_when_notes_exist(self):
        self.lesson().mkdir(parents=True)
        f = self.lesson() / "ghi-chu.md"
        f.write_text("1\n2\n3\n4\n5\n", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            self.run_()
        self.assertEqual(len(self.calls), 0)
        self.assertEqual(f.read_text(encoding="utf-8"), "1\n2\n3\n4\n5\n")

    def test_redacts_chat_and_output(self):
        self.chat.write_text("key AIza" + "B" * 30 + " mail a.b@x.vn", encoding="utf-8")
        leak = lambda p, k, m: (self.calls.append(p), {"bai_giang": "AIza" + "D" * 30, "ghi_chu": "AIza" + "C" * 30, "on_tap": "x"})[1]
        self.run_(call=leak)
        for f in self.lesson().glob("*.md"):
            t = f.read_text(encoding="utf-8")
            self.assertNotIn("AIza", t, f.name)
            self.assertNotIn("a.b@x.vn", t, f.name)
        self.assertNotIn("AIza", self.calls[0])
        self.assertNotIn("a.b@x.vn", self.calls[0])

    def test_gemini_failure_writes_nothing(self):
        def boom(p, k, m):
            raise SystemExit("429")
        with self.assertRaises(SystemExit):
            self.run_(call=boom)
        self.assertLessEqual(len((self.lesson() / "ghi-chu.md").read_text(encoding="utf-8").strip().splitlines()), 3)
        self.assertNotIn("[x]", self.prog.read_text(encoding="utf-8"))

    def test_bad_json_keys_writes_nothing(self):
        with self.assertRaises(SystemExit):
            self.run_(call=lambda p, k, m: {"ghi_chu": "x", "on_tap": "y"})
        self.assertNotIn("[x]", self.prog.read_text(encoding="utf-8"))

    def test_unknown_lesson_id_rejected_before_anything(self):
        with self.assertRaises(SystemExit):
            g.run("00-a/99-typo", self.chat, self.root, self.up, self.prog, call=self.fake, key="k", model="m")
        self.assertEqual(len(self.calls), 0)
        self.assertFalse((self.root / "lessons" / "00-a" / "99-typo").exists())

    def test_missing_key_message(self):
        env = self.root / ".env"
        env.write_text("", encoding="utf-8")
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit) as cm:
                g.load_key(env)
        self.assertIn("GEMINI_API_KEY", str(cm.exception.code))

    def test_load_key_from_env_file(self):
        env = self.root / ".env"
        env.write_text("# c\nGEMINI_API_KEY=abc\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(g.load_key(env), ("abc", "gemini-3.5-flash"))

    def test_prompt_has_structure(self):
        p = g.build_prompt(LID, "chat", "2026-12-10")
        for s in [LID, "Trạng thái hiện tại (2026-12-10)", "Lỗi người học gặp", "# Bài giảng: " + LID, "bai_giang"]:
            self.assertIn(s, p)

    def test_prompt_lists_figures(self):
        figs = [{"file": "hinh/flow-1.svg", "title": "T", "caption": "C"}]
        p = g.build_prompt(LID, "chat", "2026-12-10", figures=figs)
        self.assertIn("--- HÌNH ---", p)
        self.assertIn("hinh/flow-1.svg | T | C", p)
        self.assertNotIn("mermaid", p)
        self.assertNotIn("--- HÌNH ---", g.build_prompt(LID, "chat", "2026-12-10"))

    def test_prompt_without_figures_never_mentions_images(self):
        p = g.build_prompt(LID, "chat", "2026-12-10")
        for w in ("ảnh", "HÌNH", "mermaid", "![caption]"):
            self.assertNotIn(w, p)
        self.assertIn("giữ nguyên các đoạn code quan trọng", p)

    def test_run_passes_figures(self):
        g.run(LID, self.chat, self.root, self.up, self.prog, call=self.fake, key="k", model="m", today="2026-12-10",
              figures=[{"file": "hinh/flow-1.svg", "title": "T", "caption": "C"}])
        self.assertIn("hinh/flow-1.svg", self.calls[0])


if __name__ == "__main__":
    unittest.main()
