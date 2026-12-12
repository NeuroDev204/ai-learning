#!/usr/bin/env python3
"""Đóng zip visualizer trong deeptutor/visualizers/<id>/ và cài vào DeepTutor đang chạy.

Dùng: python3 scripts/visualizers_install.py tensor_explorer [slider_plot ...]   (không có id = cài tất cả)
Chạy lại nhiều lần được: id đã cài thì gỡ rồi nhập bản mới.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "deeptutor" / "visualizers"
UPLOAD = ROOT / "deeptutor" / "data" / "visualizer_upload"  # data/ được mount vào container ở /app/data
API = "http://localhost:8001/api/visualizers"
SKIP = ("example.json", "descent-example.json", "export-svg.js")


def read_manifest(src: Path) -> dict:
    p = src / "visualizer.json"
    if not p.is_file():
        raise ValueError(f"{src} thiếu visualizer.json")
    return json.loads(p.read_text(encoding="utf-8"))


def inline_assets(src: Path, html: str) -> str:
    """Nhúng <link stylesheet> và <script src> cục bộ vào index.html.

    DeepTutor trả asset kèm Cross-Origin-Resource-Policy: same-origin, còn iframe sandbox="allow-scripts"
    có origin rỗng, nên trình duyệt chặn mọi file con; CSP của DeepTutor cho phép 'unsafe-inline'.
    """
    shared = (src.parent / "_shared").resolve()

    def read(m: re.Match) -> str:
        # Chỉ file của chính visualizer hoặc ../_shared/<tên>; không cho thoát ra ngoài.
        f = (src / m.group(1)).resolve()
        if f.parent not in (src.resolve(), shared):
            raise ValueError(f"Không nhúng được {m.group(1)!r}: chỉ cho file cùng thư mục hoặc ../_shared/")
        return f.read_text(encoding="utf-8")

    html = re.sub(r'<link rel="stylesheet" href="([^":]+)">',
                  lambda m: "<style>" + read(m).replace("</style", "<\\/style") + "</style>", html)
    return re.sub(r'<script src="([^":]+)"></script>',
                  lambda m: "<script>" + read(m).replace("</script", "<\\/script") + "</script>", html)


def build_zip(src: Path, dest: Path) -> Path:
    if not (src / "visualizer.json").is_file():
        raise ValueError(f"{src} thiếu visualizer.json")
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.rglob("*")):
            if f.is_file() and not f.name.endswith(".test.js") and f.name not in SKIP:
                name = f"{src.name}/{f.relative_to(src).as_posix()}"
                if f.name == "index.html":
                    z.writestr(name, inline_assets(src, f.read_text(encoding="utf-8")))
                else:
                    z.write(f, name)
    return dest


def curl(*args: str) -> str:
    r = subprocess.run(["docker", "compose", "exec", "-T", "deeptutor", "curl", "-s", "-w", "\n%{http_code}", *args],
                       cwd=ROOT / "deeptutor", capture_output=True, text=True, check=True)
    body, _, code = r.stdout.rpartition("\n")
    if not code.startswith("2") and not (args[:2] == ("-X", "DELETE") and code == "404"):
        raise RuntimeError(f"API trả {code}: {body[:300]}")
    return body


def install(vid: str) -> None:
    UPLOAD.mkdir(exist_ok=True)
    try:
        build_zip(SRC / vid, UPLOAD / f"{vid}.zip")
        curl("-X", "DELETE", f"{API}/{vid}")  # gỡ bản cũ; 404 = chưa cài
        curl("-F", f"file=@/app/data/visualizer_upload/{vid}.zip", f"{API}/import")
        curl("-X", "POST", f"{API}/{vid}/enable")
    finally:
        shutil.rmtree(UPLOAD, ignore_errors=True)
    print(f"đã cài {vid}")


def main(ids: list[str]) -> None:
    for vid in ids or sorted(p.name for p in SRC.iterdir() if p.is_dir() and not p.name.startswith("_")):
        install(vid)


if __name__ == "__main__":
    main(sys.argv[1:])
