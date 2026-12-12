"""Lấy hình flow_replay / array_replay đã hiện trong một cuộc chat DeepTutor và xuất thành SVG tĩnh cho ghi chú.

Repo công khai: mọi chuỗi trong payload đi qua redact() trước khi vẽ.
"""
from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_chat import redact  # noqa: E402

VIS = Path(__file__).resolve().parent.parent / "deeptutor" / "visualizers"
# Mỗi loại hình có CLI riêng in SVG tĩnh: flow_replay = khung cuối, array_replay = dải các khung quan trọng.
EXPORT_JS = {rt: VIS / rt / "export-svg.js" for rt in ("flow_replay", "array_replay")}
KIND = "_renderer"  # khoá đánh dấu loại hình trong payload trả về từ collect(); export() bỏ đi trước khi vẽ


def _load(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except ValueError:
            return None
    return v


def _flows(meta) -> list[dict]:
    meta = _load(meta)
    if not isinstance(meta, dict):
        return []
    envs = meta.get("visualizations")
    envs = envs if isinstance(envs, list) else [meta]  # turn cũ: envelope phẳng
    out = []
    for e in envs:
        if isinstance(e, dict) and e.get("render_type") in EXPORT_JS and isinstance(e.get("payload"), dict):
            data = _load(e["payload"].get("data"))
            if isinstance(data, dict):
                out.append({**data, KIND: e["render_type"]})
    return out


def collect(db: Path, session_id: str, upto_id: int) -> list[dict]:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT e.metadata_json FROM turns t JOIN turn_events e ON e.turn_id = t.id"
            " WHERE t.session_id = ? AND t.assistant_message_id < ? AND e.type = 'result'"
            " ORDER BY t.created_at, e.seq", (session_id, upto_id)).fetchall()
    except sqlite3.Error:  # DB không có bảng turns/turn_events: ghi chú vẫn chạy, chỉ không có hình
        return []
    finally:
        con.close()
    return [d for (m,) in rows for d in _flows(m)]


def _redact(v):
    if isinstance(v, str):
        return redact(v)
    if isinstance(v, list):
        return [_redact(x) for x in v]
    if isinstance(v, dict):
        return {_redact(k): _redact(x) for k, x in v.items()}
    return v


def export(payloads: list[dict], out_dir: Path, node: str = "node") -> list[dict]:
    figs = []
    for p in payloads:
        p = _redact(p)
        js = EXPORT_JS.get(p.pop(KIND, "flow_replay"), EXPORT_JS["flow_replay"])
        try:
            r = subprocess.run([node, str(js)], input=json.dumps(p), capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError) as e:
            print(f"flow_figures: bỏ qua hình ({e})", file=sys.stderr)
            continue
        if r.returncode != 0:
            print(f"flow_figures: bỏ qua hình: {r.stderr.strip()}", file=sys.stderr)
            continue
        n = len(figs) + 1
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"flow-{n}.svg").write_text(r.stdout, encoding="utf-8")
        figs.append({"file": f"hinh/flow-{n}.svg", "title": str(p.get("title") or ""), "caption": str(p.get("caption") or "")})
    return figs
