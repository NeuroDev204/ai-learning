import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import deeptutor_patch_tool as p

FAKE = '''            parameters=[
                ToolParameter(name="title", type="string", description="Short title."),
                ToolParameter(
                    name="description",
                    type="string",
                    description="One sentence explaining what to explore or notice.",
                ),
                ToolParameter(
                    name="alt_text",
                    type="string",
                    description="Accessible description of the important visual content.",
                ),
            ],
'''


class PatchTool(unittest.TestCase):
    def test_all_three_optional(self):
        out = p.patch(FAKE)
        compile("class ToolParameter:\n  def __init__(s,**k): pass\nx=[\n" + out.split("[", 1)[1].rsplit("]", 1)[0] + "]", "x", "exec")
        self.assertEqual(out.count("required=False"), 3)

    def test_refuses_twice_and_missing(self):
        with self.assertRaises(SystemExit):
            p.patch(p.patch(FAKE))
        with self.assertRaises(SystemExit):
            p.patch("x = 1")


if __name__ == "__main__":
    unittest.main()
