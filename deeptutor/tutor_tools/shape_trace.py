"""Chạy code numpy thật và in sơ đồ mermaid: shape của tensor sau mỗi dòng.

Gia sư DeepTutor gọi qua công cụ exec (thư mục này mount read-only ở /app/curriculum/tools):
    import sys; sys.path.insert(0, "/app/curriculum/tools")
    from shape_trace import show
    show(path="/app/curriculum/upstream/.../tensors.py", func="demo_attention_einsum")   # code của bài
    show(code="import numpy as np\\nX = np.zeros((2, 3))")                               # code người học dán

Chỉ theo dõi frame chính (thân module khi chạy code/file, hoặc thân hàm `func`); hàm con được gọi bên trong
không được vẽ, để sơ đồ ngắn. Output của chính code bị nuốt; chỉ in sơ đồ (và một dòng lỗi nếu code lỗi).
"""
from __future__ import annotations

import contextlib
import io
import linecache
import os
import runpy
import sys
import traceback

MAX_LABEL = 48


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
    out.append("```")
    if error:
        out.append(f"Lỗi: {error}")
    return "\n".join(out)


def show(path: str | None = None, code: str | None = None, func: str | None = None, limit: int = 40) -> None:
    steps, error = trace(path=path, code=code, func=func)
    print(to_mermaid(steps, error, limit))
