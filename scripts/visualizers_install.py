#!/usr/bin/env python3
"""Đóng zip visualizer trong deeptutor/visualizers/<id>/ và cài vào DeepTutor đang chạy.

Dùng: python3 scripts/visualizers_install.py tensor_explorer [slider_plot ...]   (không có id = cài tất cả)
Chạy lại nhiều lần được: id đã cài thì gỡ rồi nhập bản mới.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "deeptutor" / "visualizers"
UPLOAD = ROOT / "deeptutor" / "data" / "visualizer_upload"  # data/ được mount vào container ở /app/data
API = "http://localhost:8001/api/visualizers"
SKIP = ("example.json",)


def read_manifest(src: Path) -> dict:
    p = src / "visualizer.json"
    if not p.is_file():
        raise ValueError(f"{src} thiếu visualizer.json")
    return json.loads(p.read_text(encoding="utf-8"))


def build_zip(src: Path, dest: Path) -> Path:
    if not (src / "visualizer.json").is_file():
        raise ValueError(f"{src} thiếu visualizer.json")
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.rglob("*")):
            if f.is_file() and not f.name.endswith(".test.js") and f.name not in SKIP:
                z.write(f, f"{src.name}/{f.relative_to(src).as_posix()}")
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
    for vid in ids or sorted(p.name for p in SRC.iterdir() if p.is_dir()):
        install(vid)


if __name__ == "__main__":
    main(sys.argv[1:])
