# Hình tương tác v2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Hai visualizer riêng cho DeepTutor (`tensor_explorer`, `slider_plot`) để Gemini chỉ điền JSON mà vẫn ra chart tương tác; luật dạy học nguyên tắc của `explain-to-me`; Claude có thêm `show-me` + `interactive-diagram` cạnh Archify.

**Architecture:** Nguồn mỗi visualizer ở `deeptutor/visualizers/<id>/` (manifest + `index.html` + `renderer.js` + `renderer.css` + một module logic thuần dùng được cả trong trình duyệt lẫn `node --test`). Một script Python đóng zip và nhập qua API của DeepTutor. Luật dạy nằm trong hằng `RULES` (`scripts/deeptutor_sync.py`), timer tự đẩy vào journal.

**Tech Stack:** JS thuần + SVG (iframe sandbox không mạng), Node 22 `node --test`, Python 3 + pytest, DeepTutor 1.7.5 (Docker), cc-skills.

**Spec:** `docs/superpowers/specs/2026-12-11-interactive-visuals-v2-design.md`

## Global Constraints

- Renderer: không CDN, không thư viện ngoài, không `eval`/`new Function`. JS thuần + SVG/canvas.
- Manifest theo `VisualizerManifest` (DeepTutor `visualizers/protocol.py`): `id` khớp `[a-z][a-z0-9_.-]{1,63}`, `render_target: "iframe"`, `renderer_entry: "index.html"`, `payload_kind: "json"`, `payload_format: "application/json"`, `payload_schema` nội bộ (không `$ref` ngoài), `prompt` ≤ 12 000 ký tự.
- Giao thức iframe: nhận `deeptutor:visualization:render` (`payload` trong message); gửi `deeptutor:visualization:resize` sau mỗi lần vẽ và `deeptutor:visualization:prompt` cho nút "hỏi gia sư".
- Nhãn tiếng Việt, thuật ngữ tiếng Anh kèm giải thích; có chú thích; bàn phím dùng được; tôn trọng `prefers-reduced-motion`; không tràn ngang.
- Tensor: NumPy C-order, strides tính theo số phần tử.
- `RULES` ≤ 10 dòng; giữ cấu trúc dạy hiện có.
- Repo công khai: không key, email, `/home/...`. Skill cc-skills chỉ cài ở `.claude/skills/` (gitignore), không commit lại.
- Không thêm `package.json`/dependency vào repo; `npm` chỉ chạy trong thư mục tạm ngoài repo.
- Commit trên main theo từng task; push theo quyết định của người học.

## Review Focus

- Gemini điền payload sát giới hạn schema (shape 4 chiều × 8, `params` 4 cái, `values` thiếu/thừa phần tử): renderer phải báo lỗi tiếng Việt, không trắng trang.
- Biểu thức lạ từ model (`2x` thiếu dấu `*`, `**` thay `^`, `exp(x)/0`, tên hàm không có trong danh sách): parser báo lỗi rõ hoặc ngắt đường; không treo, không chạy code.
- Nhập lại visualizer lần hai (sửa code rồi cài lại): script không lỗi, bản mới thay bản cũ.
- Iframe nhận message `render` lặp lại (người học hỏi tiếp, payload mới): vẽ lại sạch, không nhân đôi DOM hay listener.
- Màn hình hẹp (điện thoại qua tunnel): lưới tensor 8×8 và trục đồ thị không tràn ngang.

---

### Task 1: Ghi mốc L1 bằng CLI

**Files:**
- Modify: `docs/superpowers/specs/2026-12-11-interactive-visuals-v2-design.md` (mục L1, thêm kết quả)

- [ ] **Step 1: Thử ba loại có sẵn**

Run (trong `deeptutor/`), mỗi lệnh một lần, lưu log ra scratchpad:
`docker compose exec -T -u deeptutor -w /app deeptutor python -m deeptutor_cli run visualize "<câu>"` với hai câu: geogebra "đồ thị y=a*x^2 có thanh trượt a", html "lưới tensor shape (2,3) bấm vào ô hiện chỉ số"; và chat thường `run chat "Vẽ sơ đồ mermaid luồng shape (batch, seq, d_model) qua một lớp attention"`.
Expected: hai log visualize có dòng "Visualization accepted as …"; log chat có khối ```mermaid.

- [ ] **Step 2: Ghi 3–5 dòng kết quả vào spec mục L1, commit**

```bash
git add docs/superpowers/specs/2026-12-11-interactive-visuals-v2-design.md
git commit -m "docs: kết quả đo mốc L1 (visualize có sẵn)"
```

### Task 2: Luật dạy (L4)

**Files:**
- Modify: `scripts/deeptutor_sync.py` (hằng `RULES`)
- Test: `tests/test_deeptutor_sync.py` (`test_rules_ask_for_visuals`)

**Interfaces:**
- Produces: `RULES` nhắc `tensor_explorer`, `slider_plot`; journal tự cập nhật qua `ensure_journal`.

- [ ] **Step 1: Sửa test cho fail**

Trong `test_rules_ask_for_visuals`: thêm `"tensor_explorer"`, `"slider_plot"`, `"trả lời trước"` vào bộ tên phải có; đổi giới hạn thành `<= 10` dòng.

- [ ] **Step 2: Chạy, thấy fail**

Run: `python3 -m pytest tests/test_deeptutor_sync.py::SyncTests::test_rules_ask_for_visuals -q`
Expected: FAIL (`'tensor_explorer' not found`)

- [ ] **Step 3: Thêm tối đa 2 dòng vào `RULES`**

(a) giải thích: trả lời trước rồi mới giải thích; mỗi khái niệm một tên gọi nhất quán; khi so sánh đời thường thì nói giới hạn của phép so sánh. (b) trong chế độ Visualize: tensor → gợi ý người học hỏi "dùng tensor_explorer …"; hàm có tham số → "dùng slider_plot …".

- [ ] **Step 4: Chạy toàn bộ, commit**

Run: `python3 -m pytest tests -q` → tất cả PASS.

```bash
git add scripts/deeptutor_sync.py tests/test_deeptutor_sync.py
git commit -m "feat: luật dạy thêm nguyên tắc explain-to-me và hai visualizer mới"
```

### Task 3: Logic tensor (module thuần)

**Files:**
- Create: `deeptutor/visualizers/tensor_explorer/tensor.js`
- Test: `deeptutor/visualizers/tensor_explorer/tensor.test.js`

**Interfaces:**
- Produces (gắn vào `globalThis.TensorLogic` trong trình duyệt, `module.exports` trong Node):
  - `strides(shape: number[]): number[]`
  - `offset(index: number[], strides: number[]): number`
  - `unravel(flat: number, shape: number[]): number[]`
  - `canReshape(shape: number[], newShape: number[]): boolean`
  - `transpose(shape: number[], strides: number[], perm: number[]): {shape: number[], strides: number[]}`
  - `validateShape(shape: unknown): string | null` (null = hợp lệ; chuỗi = lỗi tiếng Việt; 1–4 chiều, mỗi chiều nguyên 1–8)

- [ ] **Step 1: Viết test fail** (`node:test` + `node:assert/strict`)

```js
strides([2,3,4])                         → [12,4,1]
offset([1,2,3],[12,4,1])                 → 23
unravel(23,[2,3,4])                      → [1,2,3]
canReshape([2,3,4],[6,4])                → true
canReshape([2,3,4],[5,5])                → false
transpose([2,3,4],[12,4,1],[2,0,1])      → {shape:[4,2,3], strides:[1,12,4]}
validateShape([2,9])                     → chuỗi lỗi (chiều > 8)
validateShape([1,2,3,4,5])               → chuỗi lỗi (> 4 chiều)
validateShape([2,3])                     → null
```

- [ ] **Step 2: Chạy, thấy fail**

Run: `node --test deeptutor/visualizers/tensor_explorer/`
Expected: FAIL (cannot find module / not a function)

- [ ] **Step 3: Viết `tensor.js` theo Interfaces**

- [ ] **Step 4: Chạy, thấy pass; commit**

Run: `node --test deeptutor/visualizers/tensor_explorer/` → PASS

```bash
git add deeptutor/visualizers/tensor_explorer/tensor.js deeptutor/visualizers/tensor_explorer/tensor.test.js
git commit -m "feat: logic tensor_explorer (strides, offset, reshape, transpose)"
```

### Task 4: Gói `tensor_explorer` + script cài

**Files:**
- Create: `deeptutor/visualizers/tensor_explorer/{visualizer.json,index.html,renderer.js,renderer.css,example.json}`
- Create: `scripts/visualizers_install.py`
- Test: `tests/test_visualizers_install.py`

**Interfaces:**
- Consumes: `TensorLogic` (Task 3).
- Produces: `build_zip(src: Path, dest: Path) -> Path` (zip gồm mọi file của gói **trừ** `*.test.js` và `example.json`); `main(ids: list[str]) -> None` (zip + nhập qua API + bật; chạy lại nhiều lần được). Task 6 dùng lại script này.

- [ ] **Step 1: Test fail cho `build_zip`**

`test_build_zip_excludes_tests`: thư mục tạm có `visualizer.json`, `index.html`, `renderer.js`, `a.test.js`, `example.json` → zip có đúng ba file đầu. `test_build_zip_requires_manifest`: thiếu `visualizer.json` → `ValueError`.

- [ ] **Step 2: Chạy, thấy fail** — `python3 -m pytest tests/test_visualizers_install.py -q` → FAIL (no module)

- [ ] **Step 3: Viết gói và script**

- Manifest: `id: "tensor_explorer"`, `display_name: "Tensor explorer"`, `subjects: ["mathematics","machine learning"]`, `intents: ["explore","explain"]`, `payload_schema` cho `{shape (bắt buộc), caption (bắt buộc), title?, values?, highlight?}` với giới hạn của spec, `additionalProperties: false`; `prompt` tiếng Việt kèm một payload ví dụ.
- Renderer: lưới + hàng bộ nhớ phẳng; bấm ô → tô ở cả hai, hiện multi-index / strides / offset; ô nhập shape mới (dùng `canReshape`, lỗi tiếng Việt); nút hoán vị chiều; nút "hỏi gia sư" gửi `prompt`; gửi `resize` sau mỗi lần vẽ; nhận `render` nhiều lần thì vẽ lại sạch; lỗi payload (`validateShape`, `values` sai độ dài) → hộp lỗi tiếng Việt.
- Script: tìm route import/enable bằng `grep include_router` trong `/app/deeptutor/api`, gọi backend trong container (port 8001) bằng `docker compose exec`; nếu id đã có thì gỡ rồi nhập lại.

- [ ] **Step 4: Test pass** — `python3 -m pytest tests -q` → tất cả PASS

- [ ] **Step 5: Cài và thử sống**

Run: `python3 scripts/visualizers_install.py tensor_explorer`, rồi `deeptutor_cli run visualize "dùng tensor_explorer cho tensor shape (2,3,4)"`.
Expected: log có "Visualization accepted as tensor_explorer". Trong UI chế độ Visualize, cùng câu hỏi → bấm ô [1,2,3] thấy offset 23; hoán vị (2,0,1) thấy strides [1,12,4].

- [ ] **Step 6: Commit**

```bash
git add deeptutor/visualizers/tensor_explorer scripts/visualizers_install.py tests/test_visualizers_install.py
git commit -m "feat: visualizer tensor_explorer cho DeepTutor + script cài"
```

### Task 5: Parser biểu thức (module thuần)

**Files:**
- Create: `deeptutor/visualizers/slider_plot/expr.js`
- Test: `deeptutor/visualizers/slider_plot/expr.test.js`

**Interfaces:**
- Produces (`globalThis.ExprLogic` / `module.exports`): `compile(src: string, names: string[]): (vars: Record<string, number>) => number` — ném `Error` có thông báo tiếng Việt khi cú pháp sai hoặc tên lạ. Kết quả không hữu hạn → trả `NaN`.

- [ ] **Step 1: Test fail**

```js
compile("2+3*x^2",["x"])({x:2})          → 14
compile("2^3^2",[])({})                  → 512      // ^ kết hợp phải
compile("-x^2",["x"])({x:3})             → -9       // -(x^2)
compile("sigmoid(0)",[])({})             → 0.5
compile("relu(-1)+max(1,2)",[])({})      → 2
compile("a*sin(pi/2)",["a"])({a:3})      → 3
Number.isNaN(compile("log(x)",["x"])({x:-1}))   → true
Number.isNaN(compile("1/x",["x"])({x:0}))       → true
throws: compile("2x",["x"]), compile("foo(1)",[]), compile("x**2",["x"]), compile("constructor",[])
```

- [ ] **Step 2: Chạy, thấy fail** — `node --test deeptutor/visualizers/slider_plot/` → FAIL

- [ ] **Step 3: Viết `expr.js`** — tokenizer + recursive descent, bảng hàm/hằng cố định tạo bằng `Object.create(null)`, tra bằng `Object.hasOwn`.

- [ ] **Step 4: Pass; commit**

```bash
git add deeptutor/visualizers/slider_plot/expr.js deeptutor/visualizers/slider_plot/expr.test.js
git commit -m "feat: parser biểu thức an toàn cho slider_plot"
```

### Task 6: Gói `slider_plot`

**Files:**
- Create: `deeptutor/visualizers/slider_plot/{visualizer.json,index.html,renderer.js,renderer.css,example.json}`

**Interfaces:**
- Consumes: `ExprLogic.compile` (Task 5); `scripts/visualizers_install.py` (Task 4).

- [ ] **Step 1: Viết gói**

- Manifest: `id: "slider_plot"`, schema `{expr, params (1–4: name,label,min,max,step,value), x_range [min,max], y_range?, compare_expr?, caption}`, `additionalProperties: false`; `prompt` tiếng Việt kèm ví dụ `sigmoid(a*x+b)`.
- Renderer: SVG, trục có số; mỗi tham số một `<input type=range>` có nhãn + giá trị; kéo → vẽ lại; `NaN` ngắt đường; `compare_expr` vẽ nét đứt; lỗi `compile` → hộp lỗi tiếng Việt; gửi `resize`.

- [ ] **Step 2: Cài và thử sống**

Run: `python3 scripts/visualizers_install.py slider_plot`, rồi `deeptutor_cli run visualize "dùng slider_plot cho sigmoid(a*x+b), a từ 0.1 đến 5"`.
Expected: "Visualization accepted as slider_plot". Trong UI: kéo `a` thấy đồ thị dốc hơn.

- [ ] **Step 3: Test toàn bộ; commit**

Run: `node --test deeptutor/visualizers/ && python3 -m pytest tests -q` → PASS

```bash
git add deeptutor/visualizers/slider_plot
git commit -m "feat: visualizer slider_plot cho DeepTutor"
```

### Task 7: Skill cc-skills cho Claude (L3)

**Files:**
- Modify: `CLAUDE.md` (một dòng quy tắc chọn công cụ, cạnh dòng "Hình minh họa")
- Create: `lessons/01-math-foundations/12-tensor-operations/hinh/attention-shapes.html`

- [ ] **Step 1: Tải và đọc trước khi cài**

`gh api` tải `skills/show-me` và `skills/interactive-diagram` (đủ file con) vào scratchpad; đọc SKILL.md + `references/`; không có script lạ thì chép vào `.claude/skills/<tên>/`. Đích đã có file thì dừng.
Run: `git status --short .claude` → rỗng (gitignore).

- [ ] **Step 2: Dòng `CLAUDE.md`**

Sơ đồ nhanh trong chat → `show-me`; trang giải thích → Archify; luồng có mũi tên chạy → `interactive-diagram`; thanh trượt/chart → visualizer DeepTutor (`tensor_explorer`, `slider_plot`).

- [ ] **Step 3: Diagram thử** (cần khởi động lại Claude Code để nạp skill)

Theo `interactive-diagram`: luồng shape `(batch, seq, d_model)` → Q,K,V → `QKᵀ` `(batch, seq, seq)` → softmax → `×V` → `(batch, seq, d_model)`. Build bằng npm trong scratchpad, xuất một file HTML offline. Đối chiếu shape với `upstream/phases/01-math-foundations/12-tensor-operations/`.
Run: `grep -nE "/home/|@[a-z0-9.-]+\.[a-z]{2,}|api[_-]?key" <file>` → không có dòng nào. Chép vào đường dẫn trên.

- [ ] **Step 4: Commit**

```bash
git add CLAUDE.md lessons/01-math-foundations/12-tensor-operations/hinh/attention-shapes.html
git commit -m "feat: show-me + interactive-diagram cho Claude, sơ đồ attention bài 12"
```
