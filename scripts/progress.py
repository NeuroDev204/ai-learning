"""Generate PROGRESS.md from the upstream curriculum, keeping done state."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "upstream"
PROGRESS = ROOT / "PROGRESS.md"
HEAD = "Bài hiện tại: "


def list_lessons(upstream: Path) -> list[str]:
    ids = []
    for phase in sorted(p for p in (upstream / "phases").iterdir() if p.is_dir()):
        for lesson in sorted(p for p in phase.iterdir() if p.is_dir()):
            ids.append(f"{phase.name}/{lesson.name}")
    return ids


def parse_done(text: str) -> set[str]:
    return set(re.findall(r"^- \[x\] (\S+)$", text, re.M))


def parse_skipped(text: str) -> set[str]:
    return set(re.findall(r"^- \[-\] (\S+)$", text, re.M))


def next_lesson(text: str) -> str | None:
    m = re.search(r"^- \[ \] (\S+)$", text, re.M)
    return m.group(1) if m else None


def render(lessons: list[str], done: set[str], skipped: set[str] = frozenset()) -> str:
    pending = next((i for i in lessons if i not in done and i not in skipped), None)
    out = [f"{HEAD}{pending or 'hoàn thành'}", ""]
    phase = None
    for i in lessons:
        p = i.split("/")[0]
        if p != phase:
            phase = p
            out += ["", f"## {p}", ""]
        out.append(f"- [{'x' if i in done else '-' if i in skipped else ' '}] {i}")
    return "\n".join(out) + "\n"


def regen(upstream: Path, path: Path, extra_done: set[str] = frozenset(), extra_skipped: set[str] = frozenset()) -> str:
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    done = parse_done(old) | set(extra_done)
    skipped = (parse_skipped(old) | set(extra_skipped)) - done
    text = render(list_lessons(upstream), done, skipped)
    path.write_text(text, encoding="utf-8")
    return text


def mark_done(upstream: Path, path: Path, lesson_id: str) -> str:
    if lesson_id not in list_lessons(upstream):
        raise ValueError(f"unknown lesson id: {lesson_id}")
    return regen(upstream, path, {lesson_id})


def skip(upstream: Path, path: Path, prefix: str) -> str:
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    hit = {i for i in list_lessons(upstream) if i.startswith(prefix)} - parse_done(old)
    if not hit:
        raise ValueError(f"no undone lesson starts with: {prefix}")
    return regen(upstream, path, extra_skipped=hit)


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == ["regen"]:
        regen(UPSTREAM, PROGRESS)
    elif cmd == ["done"] and len(sys.argv) == 3:
        mark_done(UPSTREAM, PROGRESS, sys.argv[2])
    elif cmd == ["skip"] and len(sys.argv) == 3:
        skip(UPSTREAM, PROGRESS, sys.argv[2])
    else:
        sys.exit("usage: progress.py regen | done <lesson-id> | skip <id-prefix>")
