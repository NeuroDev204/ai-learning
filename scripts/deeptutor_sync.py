#!/usr/bin/env python3
"""Đồng bộ DeepTutor <-> repo: khi người học gõ "xong bài" trong DeepTutor thì
tạo ghi chú (Gemini), đánh dấu xong, mở bài tiếp, commit + push, nạp KB, và
cập nhật Learning journal để cuộc chat mới tự dạy đúng bài.

Chạy định kỳ bởi systemd --user timer (xem deeptutor/README.md).
"""
from __future__ import annotations

import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_chat import redact  # noqa: E402
from ghi_chu_gemini import load_key, run as make_notes  # noqa: E402
from progress import next_lesson  # noqa: E402
from scaffold import scaffold  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "deeptutor" / "data"
TRIGGER = re.compile(r"^\s*xong\s+bài\s*[.!]*\s*$", re.I)

RULES = """Bạn là gia sư dạy AI Engineering from Scratch bằng tiếng Việt cho người chưa có nền tảng AI; người học muốn học sâu và kỹ, không vội.
Tài liệu nằm trong knowledge base ai-learning: bài gốc (goc__<bài>_...), ghi chú các bài đã học (hoc__<bài>__ghi-chu.md, on-tap.md).
Quy tắc: mỗi khái niệm mới thì ví dụ đời thường trước, định nghĩa sau, rồi mới tới code; thuật ngữ giữ tiếng Anh kèm giải thích.
Cách giải thích: trả lời trước rồi mới giải thích; mỗi khái niệm dùng một tên gọi nhất quán; khi so sánh với đời thường thì nói luôn chỗ phép so sánh không còn đúng.
Hình là việc chủ động, không chờ người học hỏi: mỗi khái niệm mới có ví dụ đời thường + một hình ngay trong câu trả lời: luồng/các bước → khối ```mermaid; hàm có tham số (sigmoid, learning rate, đạo hàm) → khối ```ggbscript có thanh trượt (vd a = Slider(0.1, 5, 0.1) rồi f(x) = 1 / (1 + exp(-a x))); mỗi hình kèm một câu nói hình cho thấy gì.
Mỗi khi câu trả lời có code numpy (code của bài hoặc người học dán), trước khi giải thích hãy gọi công cụ exec chạy: import sys; sys.path.insert(0, "/app/curriculum/tools"); from shape_trace import show; show(lesson="<id bài, vd 12-tensor-operations>", func="<tên hàm trong code bài>") (code người học: show(code=<chuỗi code>); nếu nó báo sai tên thì gọi lại với tên nó gợi ý), rồi chép nguyên khối mermaid nó in ra vào câu trả lời kèm một câu shape đổi ở bước nào; cần hình tương tác sâu hơn thì gợi ý bật chế độ Visualize: tensor → "dùng tensor_explorer cho tensor shape (...)"; hàm → "dùng slider_plot cho <biểu thức>, <tham số> từ .. đến .."; số liệu → chartjs.
Chia bài thành từng phần nhỏ, xong mỗi phần dừng chờ người học. Có code thì hiện đầy đủ, chia bước, giải thích từng dòng để người học tự gõ vào lessons/<bài>/code/; không viết hộ.
Cuối bài hỏi vài câu ôn, sửa chỗ hiểu sai, rồi nhắc người học gõ đúng hai chữ "xong bài" để hệ thống tự ghi chú và chuyển bài.
Khi người học gõ "xong bài": chỉ trả lời một câu xác nhận rằng hệ thống sẽ ghi chú và mở bài tiếp trong vài phút; không tự viết ghi chú."""


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def find_trigger(db: Path, after_id: int) -> tuple[int, str] | None:
    """Tin "xong bài" đầu tiên (id > after_id) trong một cuộc chat thật (không phải chat nhập)."""
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT m.id, m.session_id, m.content FROM messages m JOIN sessions s ON s.id = m.session_id"
            " WHERE m.role = 'user' AND m.id > ? AND s.deleted_at IS NULL AND s.id NOT LIKE 'imported_%'"
            " ORDER BY m.id", (after_id,)).fetchall()
    finally:
        con.close()
    return next(((i, s) for i, s, c in rows if TRIGGER.match(c or "")), None)


def session_markdown(db: Path, session_id: str, upto_id: int) -> str:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT role, content FROM messages WHERE session_id = ? AND id < ? ORDER BY id",
                           (session_id, upto_id)).fetchall()
    finally:
        con.close()
    parts = [f"## {'Người học' if r == 'user' else 'Gia sư'}\n\n{redact(c.strip())}\n"
             for r, c in rows if r in ("user", "assistant") and (c or "").strip()]
    return "\n".join(parts)


def status_of(lesson_dir: Path) -> str:
    """Mục "Trạng thái hiện tại" trong ghi-chu.md (rỗng nếu không có)."""
    p = lesson_dir / "ghi-chu.md"
    if not p.exists():
        return ""
    m = re.search(r"^#+\s*Trạng thái hiện tại\s*$(.*?)(?=^#|\Z)", p.read_text(encoding="utf-8"), re.M | re.S)
    return m.group(1).strip()[:1500] if m else ""


def journal(lesson: str, prev_lesson: str | None, prev_status: str, old: dict | None = None) -> dict:
    old = old or {}
    t = now_iso()
    summary = f"Đã học xong {prev_lesson}. {prev_status}".strip() if prev_lesson else ""
    return {
        "version": 1, "updated_at": t,
        "mission": {"topic": f"AI Engineering from Scratch — bài hiện tại: {lesson}",
                    "why": RULES, "level": "Mới bắt đầu, chưa có nền tảng AI", "updated_at": t},
        "last_session": {"summary": summary or (old.get("last_session") or {}).get("summary", ""),
                         "next_focus": f"Dạy bài {lesson} từ đầu: mục tiêu, ví dụ đời thường, từ vựng, rồi từng phần.",
                         "updated_at": t},
        "records": old.get("records", []),
    }


def write_journal(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def ensure_journal(path: Path, lesson: str) -> bool:
    """Ghi lại journal khi mission không còn đúng bài/quy tắc (gia sư có thể đã sửa)."""
    try:
        old = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        old = {}
    m = old.get("mission") or {}
    if m.get("why") == RULES and m.get("topic", "").endswith(lesson):
        return False
    new = journal(lesson, None, "", old)
    new["last_session"] = old.get("last_session") or new["last_session"]
    write_journal(path, new)
    return True


def kb_files(root: Path, lesson: str, done: str | None) -> dict[str, Path]:
    """Tên trong KB -> file: bài gốc của bài mới, ghi chú của bài vừa xong."""
    out: dict[str, Path] = {}
    up = root / "upstream" / "phases" / lesson
    for f in sorted(up.rglob("*.md")):
        out["goc__" + lesson.split("/")[1] + "_" + "_".join(f.relative_to(up).parts)] = f
    if done:
        for n in ("ghi-chu.md", "on-tap.md"):
            out[f"hoc__{done.split('/')[1]}__{n}"] = root / "lessons" / done / n
    return out


def sh(*cmd: str, cwd: Path) -> str:
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout


def kb_add(root: Path, files: dict[str, Path]) -> None:
    raw = root / "deeptutor" / "data" / "knowledge_bases" / "ai-learning" / "raw"
    stage = root / "deeptutor" / "data" / "kb_staging"
    stage.mkdir(exist_ok=True)
    args = []
    for name, f in files.items():
        if f.exists() and not (raw / name).exists():
            shutil.copy(f, stage / name)
            args += ["-d", f"/app/data/kb_staging/{name}"]
    try:
        if args:
            sh("docker", "compose", "exec", "-T", "-u", "deeptutor", "-w", "/app", "deeptutor",
               "python", "-m", "deeptutor_cli", "kb", "add", "ai-learning", *args, cwd=root / "deeptutor")
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def commit_push(root: Path, paths: list[str], msg: str) -> None:
    sh("git", "add", "--", *paths, cwd=root)
    diff = sh("git", "diff", "--cached", cwd=root)
    if redact(diff) != diff:  # repo công khai: không bao giờ đẩy thứ trông như key/token/email
        sh("git", "reset", "-q", cwd=root)
        raise RuntimeError("staged diff có dữ liệu nhạy cảm; đã bỏ stage, không commit")
    if diff.strip():
        sh("git", "commit", "-q", "-m", msg, cwd=root)
    sh("git", "pull", "-q", "--rebase", cwd=root)
    sh("git", "push", "-q", cwd=root)


def publish(root: Path, job: dict) -> None:
    commit_push(root, job["paths"], job["msg"])
    if job.get("new"):
        kb_add(root, kb_files(root, job["new"], job["lesson"]))


def tick(root: Path = ROOT, data: Path = DATA, call=None, do_publish=publish) -> str:
    progress = root / "PROGRESS.md"
    state_p = data / "sync_state.json"
    state = json.loads(state_p.read_text()) if state_p.exists() else {}
    save = lambda: state_p.write_text(json.dumps(state, ensure_ascii=False))  # noqa: E731
    db = data / "user" / "chat_history.db"
    jpath = data / "learning_journal" / "journal.json"
    if state.get("pending"):  # lần trước đã ghi chú xong nhưng commit/push/KB lỗi: thử lại
        do_publish(root, state["pending"])
        state.pop("pending")
        save()
    lesson = next_lesson(progress.read_text(encoding="utf-8"))
    if "after_id" not in state:  # lần đầu: bỏ qua mọi tin cũ
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        state["after_id"] = con.execute("SELECT COALESCE(MAX(id), 0) FROM messages").fetchone()[0]
        con.close()
        save()
    hit = find_trigger(db, state["after_id"])
    if not hit or not lesson:
        return "journal updated" if lesson and ensure_journal(jpath, lesson) else "idle"
    msg_id, sid = hit
    with tempfile.TemporaryDirectory() as td:
        cp = Path(td) / "chat.md"
        cp.write_text(session_markdown(db, sid, msg_id), encoding="utf-8")
        key, model = ("", "") if call else load_key(root / ".env")
        make_notes(lesson, cp, root, root / "upstream", progress, key=key, model=model,
                   **({"call": call} if call else {}))
    new = next_lesson(progress.read_text(encoding="utf-8"))
    if new:
        scaffold(new, root)
        old = json.loads(jpath.read_text(encoding="utf-8")) if jpath.exists() else {}
        write_journal(jpath, journal(new, lesson, status_of(root / "lessons" / lesson), old))
    # Ghi chú + PROGRESS đã đổi: chốt trạng thái trước khi publish để lần sau không ghi chú lại.
    state["after_id"] = msg_id
    state["pending"] = {"lesson": lesson, "new": new, "msg": f"lesson: {lesson} (DeepTutor)",
                        "paths": [f"lessons/{lesson}"] + ([f"lessons/{new}"] if new else []) + ["PROGRESS.md"]}
    save()
    do_publish(root, state["pending"])
    state.pop("pending")
    save()
    return f"done {lesson} -> {new}"


if __name__ == "__main__":
    print(now_iso(), tick())
