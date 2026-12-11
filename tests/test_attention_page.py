import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "lessons/01-math-foundations/12-tensor-operations/hinh/attention-shapes.html"


class AttentionPageTests(unittest.TestCase):
    def test_player_copy_matches_shared(self):
        # Trang tự chứa mang bản sao player; sửa _shared/player.js thì phải chép lại vào đây.
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("/* shared:player.js:start */", html)
        copy = html.split("/* shared:player.js:start */")[1].split("/* shared:player.js:end */")[0]
        shared = (ROOT / "deeptutor/visualizers/_shared/player.js").read_text(encoding="utf-8")
        self.assertEqual(copy.strip(), shared.strip())

    def test_page_is_self_contained_and_small(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertNotRegex(html, r'<script[^>]+src=|<link[^>]+href=|/home/')
        self.assertLess(len(html.encode()), 80_000)


if __name__ == "__main__":
    unittest.main()
