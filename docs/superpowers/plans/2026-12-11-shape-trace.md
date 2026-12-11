# Shape trace trong chat — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Gia sư DeepTutor tự chạy code numpy và chép sơ đồ mermaid shape từng bước vào câu trả lời, không chờ người học hỏi.

**Architecture:** `shape_trace.py` (stdlib + sys.settrace) mount read-only vào container; gia sư gọi qua công cụ `exec`; `RULES` trong `scripts/deeptutor_sync.py` ra lệnh chủ động.

**Tech Stack:** Python 3 stdlib, numpy (chỉ trong test và container), docker compose.

**Spec:** `docs/superpowers/specs/2026-12-11-shape-trace-design.md`

## Global Constraints

- Mount: `./tutor_tools:/app/curriculum/tools:ro` trong `deeptutor/docker-compose.yml`.
- API: `show(path=None, code=None, func=None, limit=40) -> None`, in ra stdout.
- Output: một khối ` ```mermaid ` `flowchart TD`; dòng code rút gọn ≤ 48 ký tự; `"` → `#quot;`; không chứa đường dẫn file; quá `limit` thì nút cuối "… còn N bước".
- Lỗi trong code đang xét: vẫn in sơ đồ các bước đã có + một dòng `Lỗi: <TênLỗi> ở dòng <n>: <thông điệp>`.
- `RULES` ≤ 10 dòng, phải chứa `shape_trace`; chủ động, không chờ người học hỏi.
- Không commit đường dẫn `/home/`, email, key.

## Review Focus

- Code người học dán có `input()`/vòng lặp vô hạn: `exec` timeout 30 s — tracer không được treo lâu hơn; RULES chỉ dùng cho code numpy ngắn.
- Biến bị gán lại cùng shape trong vòng lặp: không tạo nút trùng — chỉ ghi khi biến mới hoặc shape đổi.
- File bài gốc có `if __name__ == "__main__": main()` in rất nhiều: chạy với `func` không được chạy `main()`.
- Object có `.shape` không phải tuple số: bỏ qua, không lỗi.
- Code dạng chuỗi (người học dán) không có file: nhãn dòng lấy từ chính chuỗi.

---

### Task 1: `shape_trace.py`

**Files:**
- Create: `deeptutor/tutor_tools/shape_trace.py`
- Test: `tests/test_shape_trace.py`

**Interfaces:**
- Produces: `show(path=None, code=None, func=None, limit=40) -> None`; `trace(path=None, code=None, func=None) -> tuple[list[tuple[int, str, str, tuple[int, ...]]], str | None]` (danh sách `(lineno, dòng code, tên biến, shape)`, thông điệp lỗi hoặc None); `to_mermaid(steps, error=None, limit=40) -> str`.

- [ ] **Step 1: Viết test (numpy, `contextlib.redirect_stdout`)**

```python
ATTN = '''
import numpy as np
X = np.zeros((2, 8, 64))
Q = X @ np.zeros((64, 64))
Q = Q.reshape(2, 8, 4, 16).transpose(0, 2, 1, 3)
scores = np.einsum("bhtd,bhsd->bhts", Q, Q)
for i in range(3):
    scores = scores + 0
print("ồn ào")
'''
def test_attention_shapes_in_order():  # (tên, shape) == [("X",(2,8,64)),("Q",(2,8,64)),("Q",(2,4,8,16)),("scores",(2,4,8,8))]; không nút trùng từ vòng for
def test_show_prints_only_mermaid():  # bắt đầu "```mermaid\nflowchart TD", kết thúc "```", chứa "(2, 4, 8, 8)", không chứa "ồn ào"
def test_func_runs_only_that_function():  # file tạm có main() in "MAIN" + demo(); show(path, func="demo") không in "MAIN", có shape của demo, không chứa đường dẫn file tạm
def test_error_reported_after_steps():  # X=np.zeros((2,3)); Y=X@np.zeros((4,4)) → có "X (2, 3)" và "Lỗi: ValueError ở dòng 3"
def test_limit_and_escaping():  # 50 biến → "… còn 10 bước"; '"' → "#quot;"; dòng > 48 ký tự rút gọn có "…"
def test_non_tuple_shape_ignored():  # object có .shape = "abc" → không có trong steps, không lỗi
```

- [ ] **Step 2:** `python3 -m pytest tests/test_shape_trace.py -q` → FAIL (ModuleNotFoundError).
- [ ] **Step 3: Cài đặt** — `sys.settrace` + trace cục bộ chỉ cho frame có `co_filename` là file đang xét (code chuỗi: compile với filename `"<code>"`); ở sự kiện `line`/`return`, so `f_locals` với bản trước của frame đó, ghi `(dòng vừa chạy, tên, shape)` khi tên mới hoặc shape khác; shape hợp lệ khi là tuple int. Stdout của code chuyển vào `io.StringIO`. `func`: `runpy.run_path(path, run_name="shape_trace_target")` rồi gọi hàm dưới trace.
- [ ] **Step 4:** `python3 -m pytest tests -q` → tất cả PASS.
- [ ] **Step 5:** Bài thật: `show(path="upstream/phases/01-math-foundations/12-tensor-operations/code/tensors.py", func="demo_attention_einsum")` → mermaid có `(2, 8, 64)`, `(2, 4, 8, 16)`, `(2, 4, 8, 8)`.
- [ ] **Step 6: Commit** `git add deeptutor/tutor_tools tests/test_shape_trace.py && git commit -m "feat: shape_trace vẽ shape tensor từng bước cho gia sư"`

### Task 2: Mount + RULES chủ động + thử thật

**Files:**
- Modify: `deeptutor/docker-compose.yml`, `scripts/deeptutor_sync.py` (`RULES`), `tests/test_deeptutor_sync.py`

**Interfaces:**
- Consumes: `show(...)` từ Task 1 tại `/app/curriculum/tools`.

- [ ] **Step 1: Test** — `test_rules_ask_for_visuals` thêm `"shape_trace"`, `"/app/curriculum/tools"`, `"không chờ"`; vẫn ≤ 10 dòng.
- [ ] **Step 2:** pytest → FAIL ở `shape_trace`.
- [ ] **Step 3: Sửa RULES** — chủ động: mỗi khái niệm mới tự có ví dụ đời thường + một hình (```mermaid, hoặc ```ggbscript cho hàm có tham số); mỗi khi câu trả lời có code numpy, trước khi giải thích gọi `exec` chạy `import sys; sys.path.insert(0, "/app/curriculum/tools"); from shape_trace import show; show(path="<file>", func="<hàm>")` (code người học: `show(code=...)`) rồi chép nguyên khối mermaid + một câu shape đổi ở đâu; không chờ người học hỏi. Giữ gợi ý Visualize.
- [ ] **Step 4:** pytest → PASS.
- [ ] **Step 5: Mount** — thêm `- ./tutor_tools:/app/curriculum/tools:ro`; `docker compose up -d`; chạy `show` bài 12 trong container → có `(2, 4, 8, 8)`.
- [ ] **Step 6: Thử thật 3 lần** — `deeptutor_cli run chat "tiếp tục bài 12, phần attention bằng einsum"` (không nhắc hình). Expected ≥ 2/3 lần gọi `exec` và có ```mermaid chứa `(2, 4, 8, 8)`. Dưới 2/3: ghi ledger, báo người học.
- [ ] **Step 7: Commit** `git add deeptutor/docker-compose.yml scripts/deeptutor_sync.py tests/test_deeptutor_sync.py && git commit -m "feat: gia sư tự vẽ shape code bằng shape_trace, không chờ hỏi"`
