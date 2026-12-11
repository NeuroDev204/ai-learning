"""Create the folder for one lesson, or fill in whatever is missing. Never overwrites existing work."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "bai-giang.md": "Bài giảng",
    "ghi-chu.md": "Ghi chú",
    "on-tap.md": "Ôn tập",
    "nhat-ky-chat.md": "Nhật ký chat",
}


def scaffold(lesson_id: str, root: Path) -> Path:
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", lesson_id) or ".." in lesson_id:
        raise ValueError(f"bad lesson id: {lesson_id!r} (want <phase>/<lesson>)")
    d = root / "lessons" / lesson_id
    (d / "code").mkdir(parents=True, exist_ok=True)  # thư mục bài có thể đã có (vd hinh/): chỉ bổ sung phần thiếu
    for name, title in FILES.items():
        if not (d / name).exists():
            (d / name).write_text(
                f"# {title}: {lesson_id}\n\nBài gốc: upstream/phases/{lesson_id}/\n", encoding="utf-8"
            )
    if not any((d / "code").iterdir()):
        (d / "code" / ".gitkeep").write_text("")
    return d


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: scaffold.py <phase-slug>/<lesson-slug>")
    print(scaffold(sys.argv[1], ROOT))
