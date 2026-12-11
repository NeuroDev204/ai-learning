"""Chạy code numpy thật và in sơ đồ mermaid: shape của tensor sau mỗi dòng.

Gia sư DeepTutor gọi qua công cụ exec (thư mục này mount read-only ở /app/curriculum/tools):
    import sys; sys.path.insert(0, "/app/curriculum/tools")
    from shape_trace import show
    show(lesson="12-tensor-operations", func="demo_attention_einsum")                     # code của bài (tự tìm file)
    show(code="import numpy as np\\nX = np.zeros((2, 3))")                               # code người học dán

Chỉ theo dõi frame chính (thân module khi chạy code/file, hoặc thân hàm `func`); hàm con được gọi bên trong
không được vẽ, để sơ đồ ngắn. Output của chính code bị nuốt; chỉ in sơ đồ (và một dòng lỗi nếu code lỗi).
"""
from __future__ import annotations

import ast
import contextlib
import glob
import io
import linecache
import os
import runpy
import sys
import traceback

# Runner sandbox của DeepTutor giới hạn bộ nhớ ảo (RLIMIT_AS); OpenBLAS nhiều luồng xin trước nhiều bộ nhớ ảo nên
# numpy báo "Memory allocation still failed". Đặt 1 luồng trước khi code của bài import numpy.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

MAX_LABEL = 48
UPSTREAM = "/app/curriculum/upstream"  # bài gốc mount read-only trong DeepTutor


def _shape(v):
    try:
        s = getattr(v, "shape", None)
    except Exception:
        return None
    if isinstance(s, tuple) and all(isinstance(n, int) for n in s):
        return s
    return None


def trace(path: str | None = None, code: str | None = None, func: str | None = None):
    """Trả về (steps, error): steps = [(dòng, nội dung dòng, tên biến, shape)], error = chuỗi hoặc None."""
    if (path is None) == (code is None):
        raise ValueError("Truyền đúng một trong path hoặc code.")
    if code is not None:
        filename, lines = "<code>", code.splitlines()
        target = compile(code, filename, "exec")
        run = lambda: exec(target, {"__name__": "__main__"})
    else:
        filename = os.path.abspath(path)
        lines = None
        if func:
            with contextlib.redirect_stdout(io.StringIO()):
                ns = runpy.run_path(filename, run_name="shape_trace_target")
            fn = ns[func]
            target = fn.__code__
            run = fn
        else:
            with open(filename, encoding="utf-8") as f:
                target = compile(f.read(), filename, "exec")
            run = lambda: exec(target, {"__name__": "__main__", "__file__": filename})

    def text(n: int) -> str:
        return (lines[n - 1] if lines and 0 < n <= len(lines) else linecache.getline(filename, n)).strip()

    steps: list[tuple[int, str, str, tuple]] = []
    seen: dict[str, tuple] = {}
    state = {"line": None}

    def diff(frame):
        for name, v in list(frame.f_locals.items()):
            if name.startswith("_"):
                continue
            s = _shape(v)
            if s is not None and seen.get(name) != s:
                seen[name] = s
                n = state["line"] or frame.f_lineno
                steps.append((n, text(n), name, s))

    def local(frame, event, arg):
        if event in ("line", "return"):
            diff(frame)
            state["line"] = frame.f_lineno
        return local

    def glob(frame, event, arg):
        return local if frame.f_code is target else None

    error = None
    old = sys.gettrace()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sys.settrace(glob)
            try:
                run()
            finally:
                sys.settrace(old)
    except Exception as e:  # lỗi của code đang học là một phần bài học: báo ra, không giấu
        n = next((fr.lineno for fr in reversed(traceback.extract_tb(e.__traceback__))
                  if os.path.abspath(fr.filename) == filename or fr.filename == filename), "?")
        msg = str(e).replace(filename, os.path.basename(filename))
        error = f"{type(e).__name__} ở dòng {n}: {msg}"
    return steps, error


def _esc(s: str) -> str:
    if len(s) > MAX_LABEL:
        s = s[: MAX_LABEL - 1] + "…"
    return s.replace("&", "#amp;").replace('"', "#quot;").replace("<", "#lt;").replace(">", "#gt;")


def to_mermaid(steps, error: str | None = None, limit: int = 40) -> str:
    out = ["```mermaid", "flowchart TD"]
    shown = steps[:limit]
    for i, (_, line, name, shape) in enumerate(shown):
        out.append(f'  s{i}["{_esc(line)}<br/><b>{name} {shape}</b>"]')
        if i:
            out.append(f"  s{i - 1} --> s{i}")
    if len(steps) > limit:
        out.append(f'  more["… còn {len(steps) - limit} bước"]')
        out.append(f"  s{len(shown) - 1} --> more")
    if not steps:
        out.append('  none["Không có biến nào có shape (numpy) được tạo ra"]')
    else:
        # Tô cam bước có shape khác bước ngay trước: mắt thấy ngay chỗ shape đổi.
        chg = [f"s{i}" for i in range(1, len(shown)) if shown[i][3] != shown[i - 1][3]]
        base = [f"s{i}" for i in range(len(shown)) if f"s{i}" not in chg] + (["more"] if len(steps) > limit else [])
        out += ["  classDef base fill:#2e2b29,stroke:#5a5450,color:#e8e4de",
                "  classDef chg fill:#3d2e22,stroke:#e9a06b,color:#f3d3b8,stroke-width:2px",
                f"  class {','.join(base)} base"]
        if chg:
            out.append(f"  class {','.join(chg)} chg")
    out.append("```")
    if error:
        out.append(f"Lỗi: {error}")
    return "\n".join(out)


def _functions(path: str) -> list[str]:
    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except (OSError, SyntaxError):
        return []
    return [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]


def find_lesson_code(lesson: str, func: str | None, root: str = UPSTREAM) -> tuple[str | None, str | None]:
    """Tìm file .py trong code của bài chứa hàm `func`. Trả (đường dẫn, None) hoặc (None, lời nhắc để gọi lại)."""
    dirs = glob.glob(os.path.join(root, "phases", "*", lesson))
    if not dirs:
        return None, f"Không thấy bài {lesson!r}. Dùng đúng id thư mục bài, ví dụ 12-tensor-operations."
    files = sorted(glob.glob(os.path.join(dirs[0], "code", "**", "*.py"), recursive=True))
    found = {f: _functions(f) for f in files}
    for f, names in found.items():
        if func in names:
            return f, None
    names = sorted({n for ns in found.values() for n in ns})
    return None, (f"Không có hàm {func!r} trong code bài {lesson}. Gọi lại với một trong các hàm: "
                  + ", ".join(names) if names else f"Bài {lesson} không có file code Python.")


def show(path: str | None = None, code: str | None = None, func: str | None = None, limit: int = 40,
         lesson: str | None = None, root: str = UPSTREAM) -> None:
    if lesson:
        path, hint = find_lesson_code(lesson, func, root)
        if hint:
            print(hint)
            return
    if path is not None and not os.path.isfile(path):
        print(f"Không thấy file {os.path.basename(path)}. Dùng show(lesson=\"<id bài>\", func=\"<tên hàm>\") để tự tìm file.")
        return
    if path is not None and func and func not in _functions(path):
        print(f"Không có hàm {func!r} trong {os.path.basename(path)}. Các hàm có: " + ", ".join(_functions(path)))
        return
    steps, error = trace(path=path, code=code, func=func)
    print(to_mermaid(steps, error, limit))
