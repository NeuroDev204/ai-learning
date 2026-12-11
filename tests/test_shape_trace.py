import contextlib, io, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deeptutor" / "tutor_tools"))
import shape_trace as st

ATTN = '''
import numpy as np
X = np.zeros((2, 8, 64))
Q = X @ np.zeros((64, 64))
Q = Q.reshape(2, 8, 4, 16).transpose(0, 2, 1, 3)
scores = np.einsum("bhtd,bhsd->bhts", Q, Q)
for i in range(3):
    scores = scores + 0
print("ồn ào")
'''


def run_show(**kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        st.show(**kw)
    return buf.getvalue()


class ShapeTraceTests(unittest.TestCase):
    def test_attention_shapes_in_order(self):
        steps, err = st.trace(code=ATTN)
        self.assertIsNone(err)
        self.assertEqual([(n, s) for _, _, n, s in steps],
                         [("X", (2, 8, 64)), ("Q", (2, 8, 64)), ("Q", (2, 4, 8, 16)), ("scores", (2, 4, 8, 8))])

    def test_show_prints_only_mermaid(self):
        out = run_show(code=ATTN).strip()
        self.assertTrue(out.startswith("```mermaid\nflowchart TD"), out[:40])
        self.assertTrue(out.endswith("```"))
        self.assertIn("(2, 4, 8, 8)", out)
        self.assertNotIn("ồn ào", out)

    def test_func_runs_only_that_function(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "lesson.py"
            p.write_text("import numpy as np\n"
                         "def demo():\n    A = np.ones((3, 5))\n    B = A.T\n    return B\n"
                         "def main():\n    print('MAIN')\n"
                         "if __name__ == '__main__':\n    main()\n")
            out = run_show(path=str(p), func="demo")
        self.assertNotIn("MAIN", out)
        self.assertIn("(3, 5)", out)
        self.assertIn("(5, 3)", out)
        self.assertNotIn(d, out)

    def test_error_reported_after_steps(self):
        out = run_show(code="import numpy as np\nX = np.zeros((2, 3))\nY = X @ np.zeros((4, 4))\n")
        self.assertIn("X (2, 3)", out)
        self.assertIn("Lỗi: ValueError ở dòng 3", out)

    def test_limit_and_escaping(self):
        code = "import numpy as np\n" + "".join(f"v{i} = np.zeros(({i + 1},))\n" for i in range(50))
        self.assertIn("… còn 10 bước", run_show(code=code))
        long = 'import numpy as np\nlabel = "x"; very_long_variable_name_here = np.zeros((2, 2)) + np.ones((2, 2)) * 3\n'
        out = run_show(code=long)
        self.assertIn("#quot;", out)
        self.assertIn("…", out)
        self.assertNotIn('"x"', out)

    def test_non_tuple_shape_ignored(self):
        code = "class W:\n    shape = 'abc'\nw = W()\nimport numpy as np\nZ = np.zeros((4,))\n"
        steps, err = st.trace(code=code)
        self.assertIsNone(err)
        self.assertEqual([n for _, _, n, _ in steps], ["Z"])


if __name__ == "__main__":
    unittest.main()
