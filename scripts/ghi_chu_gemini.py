"""Turn an exported DeepTutor chat (Markdown) into lesson notes via Gemini, then mark the lesson done.

usage: python3 scripts/ghi_chu_gemini.py <phase>/<lesson> <chat.md>
Repo is public: chat and Gemini output both pass through redact() before anything is written.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_chat import redact  # noqa: E402
from progress import list_lessons, mark_done  # noqa: E402
from scaffold import scaffold  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "upstream"
PROGRESS = ROOT / "PROGRESS.md"
DEFAULT_MODEL = "gemini-3.5-flash"  # gemini-2.5-flash: 404 cho tài khoản mới (12/2026)
API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
FILES = ("bai-giang.md", "ghi-chu.md", "on-tap.md", "nhat-ky-chat.md")


def load_key(env_path: Path) -> tuple[str, str]:
    vals = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                vals[k.strip()] = v.strip().strip("'\"")
    key = os.environ.get("GEMINI_API_KEY") or vals.get("GEMINI_API_KEY", "")
    model = os.environ.get("GEMINI_MODEL") or vals.get("GEMINI_MODEL") or DEFAULT_MODEL
    if not key:
        raise SystemExit("Thiếu GEMINI_API_KEY: đặt trong .env ở gốc repo (copy từ .env.example).")
    return key, model


def build_prompt(lesson_id: str, chat_md: str, today: str, figures=()) -> str:
    hinh = "\n--- HÌNH ---\n" + "\n".join(f"{f['file']} | {f['title']} | {f['caption']}" for f in figures) + "\n" if figures else ""
    chen = "; chèn mỗi ảnh ở mục HÌNH đúng chỗ khái niệm của nó bằng `![caption](file)`" if figures else ""
    return f"""Bạn là trợ giảng. Dưới đây là toàn bộ cuộc chat học bài {lesson_id} giữa người học và gia sư.
Chỉ dựa trên nội dung chat, không bịa thêm. Viết bằng tiếng Việt, thuật ngữ giữ tiếng Anh.
Trả về JSON đúng ba khoá, giá trị là Markdown:
- "bai_giang": bắt đầu bằng "# Bài giảng: {lesson_id}", gồm mục tiêu, ví dụ đời thường, từ vựng (thuật ngữ + giải thích), rồi từng phần theo đúng thứ tự gia sư đã dạy, giữ nguyên các đoạn code quan trọng trong chat{chen}.
- "ghi_chu": bắt đầu bằng "# Ghi chú: {lesson_id}", gồm mục "## Trạng thái hiện tại ({today})" (đã học tới đâu, việc tiếp theo) và mục "## Lỗi người học gặp" (hiểu sai, lỗi code; ghi "Không có" nếu không thấy).
- "on_tap": bắt đầu bằng "# Ôn tập: {lesson_id}", gồm 3-6 câu hỏi ôn kèm đáp án ngắn, bám nội dung đã học.

{hinh}--- CHAT ---
{chat_md}
"""


def call_gemini(prompt: str, key: str, model: str) -> dict:
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }).encode()
    req = urllib.request.Request(API.format(model), data=body, method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise SystemExit("Gemini 429: hết hạn mức Gemini, thử lại sau.")
        raise SystemExit(f"Gemini lỗi HTTP {e.code}: {redact(e.read().decode(errors='replace'))[:500]}")
    except urllib.error.URLError as e:
        raise SystemExit(f"Không kết nối được Gemini: {e.reason}")
    try:
        return json.loads(data["candidates"][0]["content"]["parts"][0]["text"])
    except (KeyError, IndexError, ValueError) as e:
        raise SystemExit(f"Gemini trả về dữ liệu không đọc được ({e!r}); không ghi file nào.")


def _has_content(p: Path) -> bool:
    return p.exists() and len(p.read_text(encoding="utf-8").strip().splitlines()) > 3


def run(lesson_id: str, chat_path: Path, root: Path, upstream: Path, progress_path: Path,
        call=call_gemini, key: str = "", model: str = "", today: str = "", figures=()) -> Path:
    if lesson_id not in list_lessons(upstream):  # a typo would write notes, then fail to mark done
        raise SystemExit(f"Không có bài {lesson_id} trong upstream/phases.")
    d = root / "lessons" / lesson_id
    scaffold(lesson_id, root)  # chỉ bổ sung file/thư mục thiếu, không ghi đè
    taken = [f for f in FILES if _has_content(d / f)]
    if taken:  # check before calling Gemini: never overwrite, never burn quota
        raise FileExistsError(f"{d} đã có nội dung trong {', '.join(taken)}; không ghi đè.")
    chat = redact(chat_path.read_text(encoding="utf-8"))
    out = call(build_prompt(lesson_id, chat, today or date.today().isoformat(), figures), key, model)
    if not isinstance(out, dict) or not all(isinstance(out.get(k), str) for k in ("bai_giang", "ghi_chu", "on_tap")):
        raise SystemExit("Gemini trả thiếu khoá bai_giang/ghi_chu/on_tap; không ghi file nào.")
    (d / "bai-giang.md").write_text(redact(out["bai_giang"]).rstrip() + "\n", encoding="utf-8")
    (d / "ghi-chu.md").write_text(redact(out["ghi_chu"]).rstrip() + "\n", encoding="utf-8")
    (d / "on-tap.md").write_text(redact(out["on_tap"]).rstrip() + "\n", encoding="utf-8")
    (d / "nhat-ky-chat.md").write_text(chat.rstrip() + "\n", encoding="utf-8")
    mark_done(upstream, progress_path, lesson_id)
    return d


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: ghi_chu_gemini.py <phase>/<lesson> <chat.md>")
    k, m = load_key(ROOT / ".env")
    d = run(sys.argv[1], Path(sys.argv[2]), ROOT, UPSTREAM, PROGRESS, key=k, model=m)
    print(f"Đã ghi {d}. Tiếp theo:\n  git add lessons/{sys.argv[1]} PROGRESS.md\n  git diff --cached   # xem kỹ: không key, email\n  git commit && git push")
