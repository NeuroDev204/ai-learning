"""Vá giao diện DeepTutor 1.7.5 để lượt chat thường hiện cả lời giảng lẫn hình tương tác.

Gốc chỉ vẽ hình khi tin nhắn có capability "visualize" và khi đó ẩn lời giảng.
usage: python3 scripts/deeptutor_patch_web.py   (chạy khi container deeptutor đang chạy, chưa gắn bản vá)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHUNK = "5454-746680216bf107de.js"  # đổi khi nâng cấp DeepTutor: chunk khác tên → chạy lại và sửa tên
OUT = ROOT / "deeptutor" / "patches" / "web" / CHUNK

CONTENT = ("(0,r.jsx)(L.default,{content:e.content,language:_,messageId:e.id,isStreaming:t,"
           "readingMaterialId:b,readingMaterialRevision:k,events:v})")
EDITS = [
    ('N=(0,i.useMemo)(()=>"visualize"===e.capability&&w?(0,et.Pz)(w.metadata):null',
     'N=(0,i.useMemo)(()=>(!e.capability||"visualize"===e.capability||"chat"===e.capability)&&w?(0,et.Pz)(w.metadata):null'),
    (':N?(0,r.jsx)(eQ,{result:N}):',
     ':N?(0,r.jsxs)(r.Fragment,{children:["visualize"!==e.capability&&e.content?' + CONTENT
     + ':null,...(Array.isArray(w?.metadata?.visualizations)&&w.metadata.visualizations.length'
     + '?w.metadata.visualizations.map((v,n)=>{let x=(0,et.Pz)(v);return x?(0,r.jsx)(eQ,{result:x},"v"+n):null})'
     + ':[(0,r.jsx)(eQ,{result:N},"v0")])]}):'),
]


def patch(src: str) -> str:
    for old, new in EDITS:
        if src.count(old) != 1:
            sys.exit(f"Không thấy đúng 1 chỗ cần vá ({src.count(old)}): {old[:60]}… — DeepTutor đã đổi bản?")
        src = src.replace(old, new)
    return src


if __name__ == "__main__":
    original = subprocess.run(
        ["docker", "compose", "exec", "-T", "deeptutor", "cat", f"/app/web/.next/static/chunks/{CHUNK}"],
        cwd=ROOT / "deeptutor", check=True, capture_output=True, text=True).stdout
    if 'N=(0,i.useMemo)(()=>("visualize"' in original:
        sys.exit("Container đang dùng bản đã vá; gỡ dòng mount chunk trong docker-compose.yml rồi chạy lại.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(patch(original), encoding="utf-8")
    print(f"Đã ghi {OUT}")
