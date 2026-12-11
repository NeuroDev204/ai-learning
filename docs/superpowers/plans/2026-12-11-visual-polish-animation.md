# Làm đẹp hình + chuyển động từng bước — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Đưa 4 hình về phong cách v2 tối giản và thêm chuyển động từng bước (⏮ ◀ ⏯ ▶) cho tensor_explorer, slider_plot (gradient descent) và sơ đồ attention bài 12.

**Architecture:** Một bộ player + bảng màu dùng chung ở `deeptutor/visualizers/_shared/`, installer inline chúng vào từng visualizer. Logic thuần (thứ tự bay của phần tử, đường đi descent, máy trạng thái player) tách khỏi DOM để `node --test`. Trang attention là một file HTML tự chứa mang bản sao player, có test chống lệch.

**Tech Stack:** JS thuần + SVG/CSS transition (iframe sandbox, không CDN), Node 22 `node --test`, Python 3 + pytest, DeepTutor 1.7.5.

**Spec:** `docs/superpowers/specs/2026-12-11-visual-polish-animation-design.md`

## Global Constraints

- Màu: batch `#64748b`, seq `#2563eb`, head `#7c3aed`, d `#16a34a`, cam `#ea580c` = chỗ đổi / đang chọn. Nền sáng, ít khung, màu chỉ ở con số.
- Không thư viện ngoài, không CDN; mọi CSS/JS inline vào `index.html` khi đóng zip.
- Renderer nhận payload bọc `{format, data}` và gửi `deeptutor:visualization:resize` đồng bộ (không rAF).
- Mỗi bước tự chạy 0.5–1 s; tensor_explorer tự chạy hết ≤ ~10 s; `prefers-reduced-motion` → không tween.
- Dùng được ở 1000px và ~340px.
- Repo công khai: không key, email, `/home/`. Không sửa `upstream/`. Chữ hiển thị tiếng Việt.
- Lệnh test: `node --test deeptutor/visualizers/` và `python3 -m pytest tests -q`.

## Review Focus

1. Payload slider_plot cũ (không có `descent`, vd `example.json`) phải vẽ y như trước, không hiện player → Task 3 Step 6 chụp ảnh `example.json`.
2. Khung hẹp 340px: player, lưới 8×8 và sơ đồ attention không tràn ngang trang → Task 2/3/4 chụp ở 340px.
3. `lr` quá lớn (bóng văng ra ngoài hoặc f = Infinity) → dừng sạch kèm câu "lr quá lớn" → test `descentPath diverges`.
4. Tensor lớn nhất (8×8×8×8 = 4096) sau transpose: số bước theo hàng, tự chạy ≤ ~10 s → test `animSteps groups rows when > 24` + `intervalFor`.
5. Bấm ◀/▶ liên tục hoặc reshape giữa lúc đang tự chạy: không kẹt timer, không ô nào nằm sai chỗ → test reducer `goto pauses and clamps` + Task 2 Step 6 kiểm bằng tay.

---

### Task 1: Player + bảng màu dùng chung, installer inline `_shared`

**Files:**
- Create: `deeptutor/visualizers/_shared/player.js`, `deeptutor/visualizers/_shared/player.test.js`, `deeptutor/visualizers/_shared/theme.css`
- Modify: `scripts/visualizers_install.py` (`inline_assets`, `main`), `tests/test_visualizers_install.py` (`test_real_packages_have_valid_manifest` bỏ qua thư mục `_*`)

**Interfaces:**
- Produces (global `StepPlayer` trong trình duyệt, `module.exports` trong node):
  - `StepPlayer.reduce(state, action) -> state`; `state = {step, count, playing}`, `0 ≤ step ≤ count` (bước 0 = trạng thái ban đầu, bước `count` = xong). Action `{type}`: `first` (step 0, dừng), `prev`/`next` (±1, dừng, kẹp biên), `goto` (`{type, step}`, kẹp, dừng), `toggle` (đảo `playing`; nếu đang ở `count` thì về 0 rồi chạy), `tick` (+1; tới `count` thì `playing=false`).
  - `StepPlayer.intervalFor(count) -> ms` = `Math.max(150, Math.min(800, Math.floor(10000 / count)))`.
  - `StepPlayer.mount(container, {count, intervalMs, onStep}) -> {set(count), goto(step), destroy()}`: vẽ ⏮ ◀ ⏯ ▶, thanh tiến trình, nhãn `bước k/N`; phím ←/→/Space khi focus trong player; gọi `onStep(step, {animate})`, `animate=false` khi `prefers-reduced-motion` hoặc nhảy > 1 bước; `set(count)` về bước 0 và dừng.
  - `theme.css`: biến `--c-batch --c-seq --c-head --c-d --c-chg` đúng màu Global Constraints; lớp `.c-batch .c-seq .c-head .c-d .c-chg` (màu chữ), `.num` (monospace đậm), `.link` (nút dạng link chữ nhỏ), `.player` (thanh điều khiển).
  - Installer inline `<link rel="stylesheet" href="../_shared/X.css">` và `<script src="../_shared/X.js"></script>`.

- [ ] **Step 1: Viết test reducer** `player.test.js`:
```js
const P = require("./player.js");
const s0 = { step: 0, count: 5, playing: false };
test("next/prev clamp", () => { assert.equal(P.reduce(s0, {type:"prev"}).step, 0); assert.equal(P.reduce({...s0, step:5}, {type:"next"}).step, 5); });
test("tick stops at end", () => { const s = P.reduce({ ...s0, step: 4, playing: true }, { type: "tick" }); assert.deepEqual([s.step, s.playing], [5, false]); });
test("toggle at end restarts", () => { const s = P.reduce({ ...s0, step: 5 }, { type: "toggle" }); assert.deepEqual([s.step, s.playing], [0, true]); });
test("goto pauses and clamps", () => { const s = P.reduce({ ...s0, playing: true }, { type: "goto", step: 99 }); assert.deepEqual([s.step, s.playing], [5, false]); });
test("intervalFor", () => { assert.equal(P.intervalFor(5), 800); assert.equal(P.intervalFor(24), 416); assert.equal(P.intervalFor(4096), 150); });
```
- [ ] **Step 2:** `node --test deeptutor/visualizers/_shared/` → FAIL (`Cannot find module './player.js'`).
- [ ] **Step 3: Viết `player.js`** (reduce, intervalFor, mount; một `setInterval` duy nhất, xoá khi dừng/`set`/`destroy`) và `theme.css`.
- [ ] **Step 4:** `node --test deeptutor/visualizers/_shared/` → 5 pass.
- [ ] **Step 5: Test installer** trong `tests/test_visualizers_install.py` (thư mục tạm `visualizers/{_shared/p.js chứa "var P=1;", viz/}`):
```python
def test_inline_assets_reads_shared(self):
    html = vi.inline_assets(viz, '<script src="../_shared/p.js"></script>')
    self.assertIn("<script>var P=1;</script>", html)
def test_inline_assets_refuses_escape(self):
    with self.assertRaises(ValueError):
        vi.inline_assets(viz, '<script src="../../secret.js"></script>')
```
  và `test_real_packages_have_valid_manifest` lặp qua thư mục không bắt đầu bằng `_`.
- [ ] **Step 6:** `python3 -m pytest tests/test_visualizers_install.py -q` → 2 test mới FAIL.
- [ ] **Step 7: Sửa `inline_assets`**: đường dẫn cho phép `name` hoặc `../_shared/name`; resolve rồi bắt buộc nằm trong `src` hoặc `src.parent / "_shared"`, ngược lại `ValueError`. `main()` bỏ thư mục bắt đầu bằng `_`.
- [ ] **Step 8:** `python3 -m pytest tests -q` → tất cả pass.
- [ ] **Step 9: Commit** `feat: player từng bước + bảng màu dùng chung cho visualizer`.

### Task 2: tensor_explorer v2 + ô bay theo từng bước

**Files:**
- Modify: `deeptutor/visualizers/tensor_explorer/tensor.js`, `tensor.test.js`, `renderer.js`, `renderer.css`, `index.html` (thêm `../_shared/theme.css`, `../_shared/player.js`)

**Interfaces:**
- Consumes: `StepPlayer.mount`, `StepPlayer.intervalFor`, lớp màu trong `theme.css` (Task 1).
- Produces (thêm vào `TensorLogic`):
  - `readingOrder(shape, strides) -> number[]`: offset bộ nhớ của từng phần tử theo thứ tự đọc row-major của view.
  - `animSteps(order, lastDim) -> number[][]`: `order.length ≤ 24` → mỗi phần tử một nhóm; lớn hơn → nhóm `lastDim` phần tử liên tiếp.
  - `axisClasses(ndim) -> string[]`: 1→`[d]`, 2→`[seq,d]`, 3→`[batch,seq,d]`, 4→`[batch,head,seq,d]` (dạng `"c-batch"`…).

- [ ] **Step 1: Test** trong `tensor.test.js`:
```js
test("readingOrder contiguous", () => assert.deepEqual(T.readingOrder([2,3], [3,1]), [0,1,2,3,4,5]));
test("readingOrder transposed", () => assert.deepEqual(T.readingOrder([3,2], [1,3]), [0,3,1,4,2,5]));
test("animSteps one per element when small", () => assert.equal(T.animSteps([...Array(24).keys()], 4).length, 24));
test("animSteps groups rows when > 24", () => { const g = T.animSteps([...Array(64).keys()], 8); assert.equal(g.length, 8); assert.deepEqual(g[1], [8,9,10,11,12,13,14,15]); });
test("axisClasses", () => { assert.deepEqual(T.axisClasses(3), ["c-batch","c-seq","c-d"]); assert.deepEqual(T.axisClasses(4), ["c-batch","c-head","c-seq","c-d"]); });
```
- [ ] **Step 2:** `node --test deeptutor/visualizers/tensor_explorer/` → 5 test mới FAIL.
- [ ] **Step 3: Viết 3 hàm** trong `tensor.js`, export qua `api`.
- [ ] **Step 4:** `node --test deeptutor/visualizers/` → pass.
- [ ] **Step 5: Renderer v2 + chuyển động**:
  - Bố cục theo wireframe v2: tiêu đề `Tensor` + shape `2×3×4` số màu (`axisClasses`), một câu phụ "Bấm một ô."; khối không viền, ô xám nhạt, ô chọn cam ở lưới và hàng bộ nhớ; công thức offset một dòng, mỗi chỉ số cùng màu chiều; link `reshape · transpose · về ban đầu · hỏi gia sư`, ô nhập chỉ hiện sau khi bấm reshape/transpose; bỏ đoạn giải thích dài (chú thích copy giữ, rút còn một câu).
  - Sau reshape/transpose: lưu vị trí màn hình mỗi ô (theo offset) ở bố cục cũ, vẽ bố cục mới, `StepPlayer.mount` với `count = animSteps(...).length (+1 nếu reshape phải copy)`, `intervalMs = intervalFor(count)`. Bước k: các nhóm `< k` ở chỗ mới, nhóm `k−1` vừa bay (transform từ toạ độ cũ, CSS transition), ô bộ nhớ của nó sáng cam; bước copy cuối sắp lại hàng bộ nhớ. `animate=false` → đặt thẳng. Reshape/transpose mới trong lúc chạy → `set` lại, không chồng timer.
- [ ] **Step 6: Kiểm bằng mắt**: harness `act.html?id=tensor_explorer` (Edge headless, profile mới) chụp 1000px và 340px; bấm transpose rồi ▶ bằng Chrome DevTools MCP nếu có. Expected: giống wireframe v2, không tràn ngang ở 340px, ô bay đúng chỗ, 8×8 transpose tự chạy ≤ 10 s.
- [ ] **Step 7: Commit** `feat: tensor_explorer v2, ô bay theo từng bước khi reshape/transpose`.

### Task 3: slider_plot v2 + gradient descent

**Files:**
- Create: `deeptutor/visualizers/slider_plot/descent.js`, `descent.test.js`, `descent-example.json`
- Modify: `slider_plot/visualizer.json` (schema + prompt), `renderer.js`, `renderer.css`, `index.html`, `scripts/visualizers_install.py` (`SKIP` thêm `descent-example.json`)

**Interfaces:**
- Consumes: `StepPlayer.mount` (Task 1), `CurveLogic` và parser biểu thức hiện có.
- Produces: `DescentLogic.descentPath(fn, x0, lr, steps, xRange) -> {points: [x, y][], stopped: null | "diverged"}`; đạo hàm số trung tâm `h = 1e-4 * Math.max(1, |x|)`; `points[0] = [x0, fn(x0)]`; dừng (không thêm điểm hỏng) khi x mới ra ngoài `xRange` hoặc y không hữu hạn.
- Schema thêm `descent: {type: object, required: [x0, lr, steps], additionalProperties: false, properties: {x0: number, lr: number | string (tên tham số, pattern như params.name), steps: integer 1..100}}`; không vào `required` gốc.

- [ ] **Step 1: Test** `descent.test.js`:
```js
const sq = (x) => x * x;
test("descent shrinks toward 0", () => { const r = D.descentPath(sq, 3, 0.1, 10, [-5, 5]); assert.equal(r.points.length, 11); assert.ok(Math.abs(r.points[10][0]) < 0.4); assert.equal(r.stopped, null); });
test("descentPath diverges", () => { const r = D.descentPath(sq, 3, 1.5, 50, [-5, 5]); assert.equal(r.stopped, "diverged"); assert.ok(r.points.every(([x]) => x >= -5 && x <= 5)); });
test("non-finite stops", () => { const r = D.descentPath((x) => 1 / x, 0.5, 1, 5, [-5, 5]); assert.ok(r.points.every(([, y]) => Number.isFinite(y))); });
```
- [ ] **Step 2:** `node --test deeptutor/visualizers/slider_plot/` → FAIL.
- [ ] **Step 3: Viết `descent.js`** (cùng kiểu module với `curve.js`).
- [ ] **Step 4:** `node --test deeptutor/visualizers/` → pass; `python3 -m pytest tests -q` → pass (manifest test vẫn qua với schema mới).
- [ ] **Step 5: Renderer + manifest**:
  - v2: số trục ≥ 12px, nhãn `y` (và `y'` / `compare_label` nếu có) đặt ngay cạnh đường, bỏ hàng chú thích riêng; mỗi tham số một hàng `tên | thanh trượt | giá trị đậm`; "hỏi gia sư" thành link.
  - Có `descent`: bóng cam ở `points[k]`, vệt chấm mờ các điểm trước, dòng `bước k · x = … · f(x) = …`; `stopped` và tới cuối → câu "lr quá lớn: bóng văng ra ngoài". `lr` là tên tham số → giá trị lấy từ thanh trượt; kéo thanh trượt bất kỳ → tính lại đường đi và `set` player về 0.
  - `prompt`: thay "Không thêm khoá khác" bằng câu cho phép `descent` khi dạy gradient descent / learning rate, kèm ví dụ `expr: "x^2"`, `params: [{name: "lr", min: 0.01, max: 1.2, step: 0.01, value: 0.1}]`, `descent: {x0: 3, lr: "lr", steps: 30}`. Prompt ≤ 12000 ký tự.
  - `descent-example.json` = ví dụ đó (dùng cho harness).
- [ ] **Step 6: Kiểm bằng mắt**: harness với `example.json` (Expected: cùng nội dung như trước, không có player) và `descent-example.json` ở 1000px và 340px; kéo `lr` lên 1.2 → câu "lr quá lớn".
- [ ] **Step 7: Commit** `feat: slider_plot v2 + chế độ gradient descent từng bước`.

### Task 4: Sơ đồ attention bài 12 viết lại, tự chứa

**Files:**
- Modify (ghi đè): `lessons/01-math-foundations/12-tensor-operations/hinh/attention-shapes.html`
- Create: `tests/test_attention_page.py`

**Interfaces:**
- Consumes: nội dung `_shared/player.js` và màu của `_shared/theme.css` (Task 1), chép vào trang; player nằm giữa hai dòng đánh dấu `/* shared:player.js:start */` và `/* shared:player.js:end */`.
- Dữ liệu: 12 bước + cạnh lấy từ trang hiện tại (bundle chứa sẵn `name/shape/what/why/code` và `label` cạnh; nếu còn, `…/scratchpad/attn/src/data.js` dễ đọc hơn). Mỗi chiều gắn loại `batch|seq|head|d` (seqk tô như seq, dmodel/dhead như d).

- [ ] **Step 1: Test** `tests/test_attention_page.py`:
```python
PAGE = ROOT / "lessons/01-math-foundations/12-tensor-operations/hinh/attention-shapes.html"
def test_player_copy_matches_shared(self):
    html = PAGE.read_text(encoding="utf-8")
    copy = html.split("/* shared:player.js:start */")[1].split("/* shared:player.js:end */")[0]
    self.assertEqual(copy.strip(), (ROOT / "deeptutor/visualizers/_shared/player.js").read_text(encoding="utf-8").strip())
def test_page_is_self_contained_and_small(self):
    html = PAGE.read_text(encoding="utf-8")
    self.assertNotRegex(html, r'<script[^>]+src=|<link[^>]+href=|/home/')
    self.assertLess(len(html.encode()), 80_000)
```
- [ ] **Step 2:** `python3 -m pytest tests/test_attention_page.py -q` → FAIL (trang hiện tại không có đánh dấu, 508 KB).
- [ ] **Step 3: Viết trang**: SVG/HTML thuần; ba hàng Q/K/V; mỗi bước chỉ tên + shape số màu, không khung; bước đổi shape gạch chân cam; nhãn cạnh hiện khi rê/bấm; player 12 bước theo thứ tự dữ liệu (bước 0 = chưa chọn), bấm một bước → `goto`; ô dưới sơ đồ hiện `what/why/code` của bước đang chọn; ở bước đổi shape, số tách/gộp chuyển động (vd `64` tách thành `4` và `16`) kèm một câu vì sao. Bỏ 3 tab. Màn hẹp: sơ đồ cuộn ngang trong khung riêng, trang không tràn.
- [ ] **Step 4:** `python3 -m pytest tests -q` → pass.
- [ ] **Step 5: Kiểm bằng mắt**: Edge headless `file://` 1300px và 340px; Expected giống wireframe v2 mục 3, ▶ đi đủ 12 bước.
- [ ] **Step 6: Commit** `feat: sơ đồ attention bài 12 tối giản, chạy từng bước, không cần build`.

### Task 5: Mermaid tô bước đổi shape

**Files:**
- Modify: `deeptutor/tutor_tools/shape_trace.py` (`to_mermaid`), `tests/test_shape_trace.py`, `scripts/deeptutor_sync.py` (RULES), `tests/test_deeptutor_sync.py`

**Interfaces:**
- Produces: khối mermaid có `classDef base fill:#fff,stroke:#cbd5e1,color:#0f172a`, `classDef chg fill:#fff7ed,stroke:#ea580c,stroke-width:2px`; `class s<i> chg` cho bước có shape khác **bước ngay trước** (s0 không tô), `class … base` cho phần còn lại.

- [ ] **Step 1: Test** trong `test_shape_trace.py`:
```python
def test_changed_steps_get_chg_class(self):
    steps = [(1, "a", "A", (2, 3)), (2, "b", "B", (2, 3)), (3, "c", "C", (3, 2))]
    out = st.to_mermaid(steps)
    self.assertIn("classDef chg", out)
    self.assertRegex(out, r"class s2 chg")
    self.assertNotRegex(out, r"class [^\n]*s[01][^\n]* chg")
```
  và trong `test_deeptutor_sync.py`, `test_rules_ask_for_visuals` thêm `"classDef chg"` vào danh sách phải có (giữ ≤ 10 dòng).
- [ ] **Step 2:** `python3 -m pytest tests -q` → 2 test FAIL.
- [ ] **Step 3:** Sửa `to_mermaid`; thêm vào câu hình hiện có của RULES: "bước quan trọng/đổi shape tô bằng `classDef chg stroke:#ea580c,fill:#fff7ed`" (không thêm dòng mới).
- [ ] **Step 4:** `python3 -m pytest tests -q` → pass.
- [ ] **Step 5: Commit** `feat: mermaid tô cam bước đổi shape`.

### Task 6: Cài lên DeepTutor và kiểm thật

**Files:** không sửa code (lỗi gì thì ghi ledger và sửa trong task sở hữu).

- [ ] **Step 1:** `python3 scripts/visualizers_install.py tensor_explorer slider_plot` → mỗi id báo đã nhập và bật.
- [ ] **Step 2:** Mở zip vừa build: `index.html` không còn `src="`/`href="` tới file cục bộ, có `StepPlayer`.
- [ ] **Step 3:** CLI visualize (`deeptutor_cli run visualize "minh hoạ gradient descent với learning rate cho x^2" -l vi`; kiểm tên capability bằng `deeptutor_cli run --help` trước) → payload có `descent` và được chấp nhận.
- [ ] **Step 4:** `git grep -nE "/home/|@gmail|AIza"` trên file đã đổi → không có; báo người học Ctrl+Shift+R rồi thử trong UI.
- [ ] **Step 5:** `node --test deeptutor/visualizers/` và `python3 -m pytest tests -q` → tất cả pass.
