"""Export a Claude Code transcript (.jsonl) to redacted Markdown. Repo is public: redact everything sensitive."""
import json
import re
import sys
from pathlib import Path

PATTERNS = [
    r"sk-ant-[A-Za-z0-9_-]+",
    r"sk-[A-Za-z0-9]{20,}",
    r"AIza[0-9A-Za-z_-]{20,}",
    r"gh[pousr]_[A-Za-z0-9]{20,}",
    r"sk-[A-Za-z0-9_-]{20,}",
    r"hf_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"AKIA[0-9A-Z]{16}",
    r"xox[a-z]-[A-Za-z0-9-]+",
    r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+",
    r"cf[a-z]{2}_[A-Za-z0-9_-]{20,}",  # Cloudflare API tokens (cfat_/cfut_...)
    r"--token\s+\S+",  # cloudflared tunnel ... run --token <base64>
    r"eyJ[A-Za-z0-9+/=_-]{50,}",  # long base64 JSON blob (tunnel token)
    r"(?i:bearer)\s+[A-Za-z0-9._~+/=-]+",
    r"(?i:api[_-]?key|token|secret|password)\s*[=:]\s*\S+",
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
]
HOME = re.compile(r"/home/[^/\s]+")
REDACT = re.compile("|".join(PATTERNS))
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)


def redact(text: str) -> str:
    return HOME.sub("~", REDACT.sub("[REDACTED]", text))


def _clip(s: str, n: int) -> str:
    return s if len(s) <= n else s[:n] + "… [đã cắt]"


def _text(content, max_tool_chars: int) -> str:
    # redact first, clip after: a cut must never split a key
    if isinstance(content, str):
        return content
    parts = []
    for b in content if isinstance(content, list) else []:
        if not isinstance(b, dict):
            continue
        t = b.get("type")
        if t == "text":
            parts.append(redact(b.get("text", "")))
        elif t == "tool_use":
            parts.append(f"*[công cụ: {b.get('name', '?')}]*")
        elif t == "tool_result":
            c = b.get("content", "")
            if isinstance(c, list):
                c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
            parts.append("> " + _clip(redact(str(c)), max_tool_chars).replace("\n", "\n> "))
    return "\n\n".join(p for p in parts if p)


def export(jsonl: Path, out: Path, max_tool_chars: int = 500, since: str = "") -> None:
    if out.exists():
        old = out.read_text(encoding="utf-8").strip().splitlines()
        if len(old) > 3:  # more than the scaffold stub: real content, never overwrite
            raise FileExistsError(f"{out} already has content; export to another file")
    chunks = []
    for raw in jsonl.read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        if d.get("type") not in ("user", "assistant"):
            continue
        if since and d.get("timestamp", "") < since:  # ISO-8601 UTC strings sort lexically
            continue
        msg = d.get("message") or {}
        body = REMINDER.sub("", _text(msg.get("content"), max_tool_chars)).strip()
        if body and not body.startswith("Base directory for this skill"):
            who = "Người học" if d["type"] == "user" else "Gia sư"
            chunks.append(f"## {who}\n\n{redact(body)}\n")
    out.write_text("\n".join(chunks), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit("usage: export_chat.py <session.jsonl> <out.md> [since-ISO-timestamp]")
    export(Path(sys.argv[1]), Path(sys.argv[2]), since=sys.argv[3] if len(sys.argv) == 4 else "")
