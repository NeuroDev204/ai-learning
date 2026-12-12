import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import deeptutor_patch_py as p

FAKE = '''from typing import Any


def _as_str(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _as_api_key(value: Any) -> str | list[str]:
    if isinstance(value, list):
        return [key for item in value if (key := _as_str(item))]
    return _as_str(value)
'''


def patched():
    ns = {}
    exec(p.patch(FAKE), ns)
    return ns["_as_api_key"]


class PatchTest(unittest.TestCase):
    def test_splits_commas(self):
        f = patched()
        self.assertEqual(f("a,b"), ["a", "b"])
        self.assertEqual(f(" a , b ,"), ["a", "b"])

    def test_single_unchanged(self):
        f = patched()
        self.assertEqual(f("a"), "a")
        self.assertEqual(f(""), "")
        self.assertEqual(f(None), "")
        self.assertEqual(f(["a", " b "]), ["a", "b"])

    def test_refuses_twice(self):
        with self.assertRaises(SystemExit):
            p.patch(p.patch(FAKE))

    def test_refuses_missing(self):
        with self.assertRaises(SystemExit):
            p.patch("x = 1")


if __name__ == "__main__":
    unittest.main()
