"""Vá DeepTutor 1.7.5: `title`, `description`, `alt_text` của tool submit_visualization thành tuỳ chọn.

Model nhỏ (gemini flash-lite) hay bỏ quên `title` (đặt vào payload) nên tool từ chối cả 4 vòng và bài không có hình.
execute() đã dùng `kwargs.get(...) or ""` nên thiếu thì chỉ để trống.
usage: python3 scripts/deeptutor_patch_tool.py   (chạy khi container deeptutor đang chạy, chưa gắn bản vá)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = "/app/deeptutor/visualizers/tool.py"  # đổi khi nâng cấp DeepTutor: file khác chỗ → sửa đường dẫn
OUT = ROOT / "deeptutor" / "patches" / "visualize_tool.py"
MARK = "# ai-learning: title tuỳ chọn"

EDITS = [
    ('ToolParameter(name="title", type="string", description="Short title."),',
     f'ToolParameter(name="title", type="string", description="Short title.", required=False),  {MARK}'),
    ('description="One sentence explaining what to explore or notice.",\n',
     'description="One sentence explaining what to explore or notice.",\n                    required=False,\n'),
    ('description="Accessible description of the important visual content.",\n',
     'description="Accessible description of the important visual content.",\n                    required=False,\n'),
]


def patch(src: str) -> str:
    for old, new in EDITS:
        if src.count(old) != 1:
            sys.exit(f"Không thấy đúng 1 chỗ cần vá ({old[:40]}…): DeepTutor đã đổi hoặc file đã được vá.")
        src = src.replace(old, new)
    return src


if __name__ == "__main__":
    original = subprocess.run(
        ["docker", "compose", "exec", "-T", "deeptutor", "cat", SRC],
        cwd=ROOT / "deeptutor", check=True, capture_output=True, text=True).stdout
    if MARK in original:
        sys.exit("Container đang dùng bản đã vá; gỡ dòng mount visualize_tool.py trong docker-compose.yml rồi chạy lại.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(patch(original), encoding="utf-8")
    print(f"Đã ghi {OUT}")
