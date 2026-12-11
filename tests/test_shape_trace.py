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
    def test_changed_steps_get_chg_class(self):
        steps = [(1, "a", "A", (2, 3)), (2, "b", "B", (2, 3)), (3, "c", "C", (3, 2))]
        out = st.to_mermaid(steps)
        self.assertIn("classDef chg", out)
        self.assertRegex(out, r"class s2 chg")
        self.assertNotRegex(out, r"class [^\n]*s[01][^\n]* chg")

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


class SandboxEnvTests(unittest.TestCase):
    def test_single_thread_blas_by_default(self):
        # Runner DeepTutor giới hạn RLIMIT_AS; OpenBLAS nhiều luồng xin bộ nhớ ảo lớn và numpy không import được.
        import os, subprocess
        r = subprocess.run([sys.executable, "-c", "import os, sys; sys.path.insert(0, sys.argv[1]); import shape_trace; "
                            "print(os.environ.get('OPENBLAS_NUM_THREADS'), os.environ.get('OMP_NUM_THREADS'))",
                            str(Path(st.__file__).parent)], capture_output=True, text=True,
                           env={k: v for k, v in os.environ.items() if k not in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")})
        self.assertEqual(r.stdout.split(), ["1", "1"])


class LessonLookupTests(unittest.TestCase):
    """Gia sư chỉ biết id bài + tên hàm; đoán sai đường dẫn file (vd tensor_ops.py) là chuyện thường."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        code = Path(self.tmp.name) / "phases" / "01-math" / "12-tensor-operations" / "code"
        code.mkdir(parents=True)
        (code / "tensors.py").write_text("import numpy as np\ndef demo_x():\n    A = np.ones((2, 3))\n    return A\n")
        (code / "other.py").write_text("def helper():\n    pass\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_lesson_and_func_find_the_file(self):
        out = run_show(lesson="12-tensor-operations", func="demo_x", root=self.tmp.name)
        self.assertIn("A (2, 3)", out)

    def test_unknown_func_lists_functions(self):
        out = run_show(lesson="12-tensor-operations", func="demo_attention", root=self.tmp.name)
        self.assertIn("demo_x", out)
        self.assertIn("helper", out)
        self.assertNotIn(self.tmp.name, out)

    def test_unknown_lesson_says_so(self):
        out = run_show(lesson="99-khong-co", func="demo_x", root=self.tmp.name)
        self.assertIn("99-khong-co", out)
        self.assertNotIn("Traceback", out)

    def test_wrong_path_does_not_crash(self):
        out = run_show(path=str(Path(self.tmp.name) / "tensor_ops.py"), func="demo_x")
        self.assertIn("Không thấy file", out)
        self.assertNotIn("Traceback", out)


if __name__ == "__main__":
    unittest.main()
