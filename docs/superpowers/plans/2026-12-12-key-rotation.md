# Xoay nhiều API key Gemini — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Cho ô API key trong Providers nhận `k1,k2,k3` và tự xoay vòng các key, dùng `KeyPool` mà DeepTutor đã có sẵn.

**Architecture:** Vá đúng một chỗ trong `_as_api_key` của `services/config/provider_runtime.py`: chuỗi nào có dấu phẩy thì tách thành danh sách. File đã vá được tạo bằng script: script lấy bản gốc từ container, thay đúng 1 chỗ, rồi file được mount read-only qua docker-compose. Cách làm giống `scripts/deeptutor_patch_web.py`.

**Tech Stack:** Python 3 (stdlib), pytest, docker compose, DeepTutor 1.7.5.

**Spec:** `docs/superpowers/specs/2026-12-12-key-rotation-design.md`

## Global Constraints
- Không in hay commit key thật. Mọi kiểm tra chỉ dùng key giả (`"a"*39`…) hoặc chỉ in kiểu và độ dài.
- Không sửa `upstream/`. Không commit gì trong `deeptutor/data/`.
- Repo công khai: chạy `git diff --cached` trước khi commit, đảm bảo không có key, email hay `/home/`.

## Review Focus
- Một key, không có dấu phẩy: vẫn trả về `str` như trước khi vá.
- Dấu phẩy thừa hoặc có khoảng trắng (`" a , b ,"`): ra `["a","b"]`, không có phần tử rỗng.
- Chạy lại script khi container đang dùng bản đã vá: script báo lỗi rõ ràng, không vá chồng lên.
- Sau khi nâng cấp DeepTutor mà chỗ cần thay đã đổi dạng: script báo lỗi rõ ràng, không ghi ra file hỏng.

---

### Task 1: Script vá `_as_api_key` + test + mount

**Files:**
- Create: `scripts/deeptutor_patch_py.py`
- Create: `tests/test_deeptutor_patch_py.py`
- Generate: `deeptutor/patches/provider_runtime.py` (script sinh ra; commit file này như với `patches/web/`)
- Modify: `deeptutor/docker-compose.yml` (thêm 1 dòng mount, đặt sau dòng mount chunk web)
- Modify: `deeptutor/patches/README.md` (thêm 1 mục)

**Interfaces:**
- Produces: `patch(src: str) -> str` trong `scripts/deeptutor_patch_py.py`. Hàm thay đúng 1 lần `OLD` bằng `NEW`. Nếu số lần gặp `OLD` khác 1 thì `sys.exit` với thông báo "Không thấy đúng 1 chỗ cần vá".
- Hằng số: `SRC = "/app/deeptutor/services/config/provider_runtime.py"`, `OUT = ROOT/"deeptutor"/"patches"/"provider_runtime.py"`, `MARK = "# ai-learning: k1,k2 → xoay key"`.

`OLD` (nguyên văn trong 1.7.5):
```python
def _as_api_key(value: Any) -> str | list[str]:
    if isinstance(value, list):
```
`NEW`:
```python
def _as_api_key(value: Any) -> str | list[str]:
    if isinstance(value, str) and "," in value:  # ai-learning: k1,k2 → xoay key
        value = value.split(",")
    if isinstance(value, list):
```
Dòng tiếp theo trong bản gốc là `return [key for item in value if (key := _as_str(item))]`, nên phần strip và bỏ phần tử rỗng đã có sẵn.

- [ ] **Step 1: Viết test.**
  - Nạp `scripts/deeptutor_patch_py.py` bằng `importlib`.
  - Nguồn giả `FAKE` gồm: `from typing import Any`, `_as_str` gốc, và `_as_api_key` gốc (đoạn `OLD` ở trên cộng 2 dòng còn lại của hàm).
  - Chạy `exec(mod.patch(FAKE), ns)` rồi kiểm tra:
    - `test_splits_commas`: `ns["_as_api_key"]("a,b") == ["a","b"]`; `(" a , b ,") == ["a","b"]`
    - `test_single_unchanged`: `("a") == "a"`; `("") == ""`; `(None) == ""`; `(["a"," b "]) == ["a","b"]`
    - `test_refuses_twice`: `patch(mod.patch(FAKE))` raise `SystemExit`, vì sau lần vá đầu `OLD` không còn nữa
    - `test_refuses_missing`: `patch("x = 1")` raise `SystemExit`
- [ ] **Step 2:** Chạy `python3 -m pytest tests/test_deeptutor_patch_py.py -q`. Kỳ vọng: FAIL vì chưa có module.
- [ ] **Step 3:** Viết `scripts/deeptutor_patch_py.py`, theo bố cục của `deeptutor_patch_web.py`:
  - Docstring tiếng Việt.
  - Trong `__main__`: lấy file gốc bằng `docker compose exec -T deeptutor cat $SRC`.
  - Nếu file lấy về đã có `MARK` thì `sys.exit("Container đang dùng bản đã vá; gỡ dòng mount provider_runtime.py rồi chạy lại.")`.
  - Ghi kết quả vào `OUT`.
- [ ] **Step 4:** Chạy `python3 -m pytest tests/test_deeptutor_patch_py.py -q`. Kỳ vọng: 4 passed.
- [ ] **Step 5:** Chạy `python3 scripts/deeptutor_patch_py.py`. Kỳ vọng: in `Đã ghi .../provider_runtime.py`. So bản gốc với `OUT` bằng `git diff --no-index`: chỉ khác 2 dòng.
- [ ] **Step 6:** Sửa cấu hình và tài liệu:
  - `docker-compose.yml`: ngay sau dòng mount chunk web, thêm `      - ./patches/provider_runtime.py:/app/deeptutor/services/config/provider_runtime.py:ro`
  - `patches/README.md`: thêm mục "Xoay key" gồm 3 ý:
    - Nhập `k1,k2,k3` vào ô API key của connection.
    - Mỗi key phải thuộc một project AI Studio riêng.
    - Khi nâng cấp DeepTutor: gỡ dòng mount, chạy lại script, rồi mount lại.
- [ ] **Step 7:** Chạy `cd deeptutor && docker compose up -d deeptutor`. Sau đó chạy lại bài thử dùng key giả `scratchpad/proof.py`, bỏ phần monkeypatch. Kỳ vọng:
  - Dòng `comma` in ra `llm: list 3 | emb: list 3`.
  - Dòng `single` in ra `str`.
  - Web vẫn trả 200, log container không có Traceback.
- [ ] **Step 8:** Commit:
  - `git add` 7 file: spec, plan, script, test, `patches/provider_runtime.py`, compose, `patches/README.md`.
  - Chạy `git diff --cached | grep -nE 'AIza|@gmail|/home/'`. Kỳ vọng: không có dòng nào.
  - `git commit -m "feat: xoay nhiều key Gemini (k1,k2 trong ô API key)"`
