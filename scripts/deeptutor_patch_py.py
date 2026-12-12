"""Vá DeepTutor 1.7.5 để ô API key nhận `k1,k2,k3` và tự xoay key.

DeepTutor đã có KeyPool (xoay vòng, nghỉ 60 giây sau 2 lần 429) nhưng chỉ bật khi api_key là danh sách.
Bản vá tách chuỗi có dấu phẩy thành danh sách trong `_as_api_key`.
usage: python3 scripts/deeptutor_patch_py.py   (chạy khi container deeptutor đang chạy, chưa gắn bản vá)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = "/app/deeptutor/services/config/provider_runtime.py"  # đổi khi nâng cấp DeepTutor: file khác chỗ → sửa đường dẫn
OUT = ROOT / "deeptutor" / "patches" / "provider_runtime.py"
MARK = "# ai-learning: k1,k2 → xoay key"

OLD = ("def _as_api_key(value: Any) -> str | list[str]:\n"
       "    if isinstance(value, list):\n")
NEW = ("def _as_api_key(value: Any) -> str | list[str]:\n"
       f'    if isinstance(value, str) and "," in value:  {MARK}\n'
       '        value = value.split(",")\n'
       "    if isinstance(value, list):\n")


def patch(src: str) -> str:
    if src.count(OLD) != 1:
        sys.exit("Không thấy đúng 1 chỗ cần vá (_as_api_key): DeepTutor đã đổi hoặc file đã được vá.")
    return src.replace(OLD, NEW)


if __name__ == "__main__":
    original = subprocess.run(
        ["docker", "compose", "exec", "-T", "deeptutor", "cat", SRC],
        cwd=ROOT / "deeptutor", check=True, capture_output=True, text=True).stdout
    if MARK in original:
        sys.exit("Container đang dùng bản đã vá; gỡ dòng mount provider_runtime.py trong docker-compose.yml rồi chạy lại.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(patch(original), encoding="utf-8")
    print(f"Đã ghi {OUT}")
