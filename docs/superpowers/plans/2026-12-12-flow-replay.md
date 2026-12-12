# flow_replay — mỗi khái niệm một hình tự chạy — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mỗi mục khái niệm trong bài giảng của gia sư DeepTutor có một hình `flow_replay` tự chạy. Cùng hình đó xuất thành SVG tĩnh để chèn vào `bai-giang.md`.

**Architecture:**
- `flow.js` là module JS thuần, không dùng DOM. Nó chuẩn hoá payload, xếp bố cục, tính trạng thái từng bước và sinh SVG. Renderer trong iframe và bộ xuất SVG cho ghi chú dùng chung module này.
- Bản vá chat tách câu trả lời theo `##`, rồi chạy Visualize lần lượt cho từng mục. Kết quả là mảng `visualizations`. Sau đó khôi phục `model_turn` của lượt chat.
- Chunk web được vá để vẽ cả mảng hình.
- Khi "xong bài", bộ đồng bộ đọc `turn_events` và xuất SVG ra `lessons/<id>/hinh/`.

**Tech Stack:** JS thuần + SVG (iframe sandbox), Node 22 `node --test`, Python 3 + pytest + jsonschema (đã cài), DeepTutor 1.7.5, docker compose.

**Spec:** `docs/superpowers/specs/2026-12-12-flow-replay-design.md`

## Global Constraints
- Không thêm dependency, không dùng CDN. Iframe sandbox chỉ chạy script, không có mạng.
- Repo công khai: không để lộ key, email hay `/home/`.
  - Chữ do model sinh ra phải qua `redact()` trước khi ghi vào `lessons/`.
  - Không sửa `upstream/`. Không commit `deeptutor/data/`.
- Hằng số theo spec: `MIN_LESSON_CHARS = 600`, `MIN_SECTION_CHARS = 400`, `MAX_VISUALS = 4`, `intervalMs ≈ 2200`.
- Payload `flow_replay`:
  - `nodes`: 2–8 phần tử; `label` ≤ 60 ký tự, `value` ≤ 40.
  - `edges`: 1–10 phần tử; `label` ≤ 24.
  - `steps`: 1–8 phần tử; `note` ≤ 160.
  - `caption` ≤ 400, `title` ≤ 120.
  - `kind` ∈ `input|op|output|warn`.
  - Cho phép có vòng.
- `flow_replay` không có nút "hỏi gia sư". `tensor_explorer` và `slider_plot` giữ nguyên.
- Lệnh test: `node --test deeptutor/visualizers/` và `python3 -m pytest tests -q`.

## Review Focus
- Bài giảng chỉ có 1 mục, hoặc không có `##`: vẫn ra đúng 1 hình, không phải 0.
- Lượt ngay sau một lượt có hình: gia sư vẫn nhớ câu hỏi trước. Phải kiểm bằng `model_turn` trong DB, không chỉ đọc code.
- Payload có id sai, có vòng, hoặc chữ chứa `<`, `&`, `"`: hình vẫn vẽ được, SVG vẫn là XML hợp lệ.
- Máy chạy bộ đồng bộ không có `node`: ghi chú vẫn được tạo, chỉ thiếu hình, kèm cảnh báo.
- Có ≥ 2 hình trong một tin nhắn: mỗi iframe cao đúng, và chỉ chạy khi người dùng cuộn tới.

---

### Task 1: `flow.js` — logic thuần + SVG

**Files:**
- Create: `deeptutor/visualizers/flow_replay/flow.js`. Bọc UMD giống `tensor.js`: trong trình duyệt là `globalThis.FlowLogic`, trong node là `module.exports`.
- Test: `deeptutor/visualizers/flow_replay/flow.test.js`

**Interfaces (Produces):**
- `normalize(payload) -> {title, caption, nodes:[{id,label,value,kind}], edges:[{from,to,label}], steps:[{lit:[id], note, values:{id:str}}]}`
  - Bỏ cạnh, id trong `lit` và khoá trong `values` nếu chúng trỏ tới nút không tồn tại.
  - Ném `Error` (thông điệp tiếng Việt) nếu sau khi lọc còn < 2 nút hoặc 0 bước.
- `layout(model) -> {pos:{[id]:{x,y,layer}}, back:Set<number>, width, height}`
  - `back` là tập chỉ số các cạnh quay ngược, tìm bằng DFS theo thứ tự `nodes`.
  - Bỏ các cạnh đó rồi xếp tầng: tầng của nút = độ dài đường dài nhất dẫn tới nó. Xếp trái sang phải.
- `frame(model, k) -> {lit:Set<id>, fresh:Set<id>, edges:Set<number>, values:{[id]:str}, note:str}`
  - `k = 0`: mọi thứ mờ.
  - Bước k: `lit` là hợp của `lit` các bước 1..k; `fresh` là các nút mới sáng ở bước k.
  - Một cạnh sáng khi cả hai đầu đều sáng.
  - `values`: bắt đầu từ `value` gốc của nút, rồi lần lượt ghi đè bằng `values` của các bước 1..k.
- `toSvg(model, lay, fr, {static}) -> string`
  - Mỗi nút là `<g data-node="id" class="node kind-… lit|dim|fresh">`. Mỗi cạnh là `<path data-edge="i" …>`.
  - Màu cơ bản ghi thẳng vào thuộc tính `fill`/`stroke`, lấy giá trị từ `_shared/theme.css`. Nhờ vậy GitHub hiện đúng màu mà không cần CSS ngoài.
  - `static: true`: thêm `<rect>` nền tối và caption ở dưới.
  - Mọi chữ đi qua `esc()` để escape `& < > " '`. Không dùng `<foreignObject>`.

- [ ] **Step 1: Viết test** (`node:test` + `assert/strict`):
  - `normalize bỏ tham chiếu sai`: cạnh `{from:"a",to:"zz"}` bị bỏ; `lit:["a","zz"]` thành `["a"]`.
  - `normalize ném khi < 2 nút`: `assert.throws`.
  - `layout tầng theo đường dài nhất`: với a→b, b→c, a→c thì layer a=0, b=1, c=2.
  - `layout xử lý vòng`: với p→l, l→g, g→u, u→p thì `back` = {chỉ số của u→p}, layer p=0, u=3.
  - `frame cộng dồn`: với steps `[{lit:[a]},{lit:[b],values:{a:"0.1"}}]`:
    - `frame(m,2)`: lit {a,b}, fresh {b}, cạnh a→b sáng, `values.a === "0.1"`;
    - `frame(m,0).lit.size === 0`.
  - `toSvg escape`: label `a<b & "c"` cho ra `a&lt;b &amp; &quot;c&quot;`, và không chứa `<b`.
  - `toSvg static có nền và caption`: có `<rect` và có caption.
- [ ] **Step 2:** `node --test deeptutor/visualizers/flow_replay/` → FAIL (`Cannot find module './flow.js'`).
- [ ] **Step 3:** Viết `flow.js`.
- [ ] **Step 4:** `node --test deeptutor/visualizers/` → pass hết, kể cả test cũ.
- [ ] **Step 5:** Commit `feat(flow_replay): logic bố cục + SVG thuần`.

### Task 2: Gói visualizer `flow_replay`

**Files:**
- Create: `deeptutor/visualizers/flow_replay/visualizer.json`, `example.json`, `index.html`, `renderer.js`, `renderer.css`
- Test: `tests/test_flow_replay_package.py`

**Interfaces:**
- Consumes: `FlowLogic` (Task 1), `StepPlayer` (`_shared/player.js`).

**`visualizer.json`:**
- `id: "flow_replay"`, `render_target: "iframe"`, `renderer_entry: "index.html"`, `payload_kind: "json"`, `priority: 60`.
- `payload_schema`: theo Global Constraints. Mọi object đều có `additionalProperties: false`. Bắt buộc `nodes`, `edges`, `steps`, `caption`.
- `description` (tiếng Anh): dùng cho quy trình hoặc luồng dữ liệu đi qua từng bước, ví dụ stable softmax, backprop, gradient descent, pipeline.
- `prompt` (tiếng Việt) phải nói rõ:
  - Mọi số trong hình lấy đúng từ đoạn bài giảng, không bịa.
  - Mỗi mũi tên là một động từ ngắn.
  - Mỗi bước làm sáng 1–2 nút và có một câu ghi chú.
  - Vòng lặp thì vẽ cạnh quay lại.
  - Kèm một ví dụ đầy đủ: softmax ổn định `[1000, 1001, 1002]` qua các bước trừ max → exp → chia tổng, cùng nút `warn` cho `exp(1000) = inf`.

**`example.json`:** chính ví dụ trong `prompt`.

**Renderer:**
- Nhận `deeptutor:visualization:render`, gọi `normalize`. Nếu lỗi: hiện `Không vẽ được hình: <thông điệp>` rồi báo resize.
- Dựng SVG từ `toSvg(...frame(model, 0))` bằng `DOMParser` (`image/svg+xml`) rồi `importNode`. Chữ đã được escape trong `toSvg`.
- Mỗi bước: đổi class và chữ giá trị theo `data-node`/`data-edge` của `frame(model, k)`, và hiện `note` bên dưới.
- `StepPlayer.mount(..., {count: steps.length, intervalMs: 2200})`.
- `IntersectionObserver` (threshold 0.5): lần đầu hình vào khung nhìn thì gọi `.play()` một lần. Nếu `prefers-reduced-motion` thì `goto(count)`.
- Báo resize bằng `document.body.offsetHeight`, giống `slider_plot`.
- Không có nút hay link "hỏi gia sư".

- [ ] **Step 1: Viết test** (`unittest` + `jsonschema.validate`):
  - `test_example_valid`: `example.json` hợp lệ theo `payload_schema`.
  - `test_schema_rejects`: payload chỉ 1 nút → `ValidationError`; payload có khoá lạ → `ValidationError`.
  - `test_no_ask_tutor`: `renderer.js` không chứa `deeptutor:visualization:prompt`.
  - `test_autoplay_on_view`: `renderer.js` chứa `IntersectionObserver` và `.play(`.
- [ ] **Step 2:** `python3 -m pytest tests/test_flow_replay_package.py -q` → FAIL.
- [ ] **Step 3:** Viết đủ 5 file.
- [ ] **Step 4:** `python3 -m pytest tests -q` → pass, kể cả `test_real_packages_have_valid_manifest` cho thư mục mới.
- [ ] **Step 5:** Mở `index.html` bằng Chrome devtools, gửi `postMessage` render với `example.json`. Kỳ vọng:
  - Console không có lỗi.
  - Cuộn tới thì chạy đủ 4 bước rồi dừng ở bước cuối.
  - Nút `warn` mang màu cảnh báo.
  Chụp ảnh.
- [ ] **Step 6:** Commit `feat(flow_replay): gói visualizer tự chạy khi cuộn tới`.

### Task 3: Backend — mỗi mục một hình + giữ `model_turn`

**Files:**
- Create: `deeptutor/patches/chat_visuals.py`. Python thuần, không import DeepTutor.
- Modify: `deeptutor/patches/chat_capability.py`
- Modify: `deeptutor/docker-compose.yml`: thêm `- ./patches/chat_visuals.py:/app/deeptutor/agents/chat/chat_visuals.py:ro`
- Test: `tests/test_chat_visuals.py`. Import bằng cách thêm `deeptutor/patches` vào `sys.path`.

**Interfaces (Produces, trong `chat_visuals.py`):**
- `split_concepts(answer: str) -> list[str]`
  - Cắt tại các dòng khớp `^#{2,3}\s`. Mỗi phần giữ dòng tiêu đề của nó.
  - Phần mở đầu trước tiêu đề đầu tiên gộp vào mục đầu.
  - Không có tiêu đề nào thì trả `[answer]`.
- `should_draw(section: str) -> bool`. Trả False khi gặp một trong các trường hợp:
  - `len < MIN_SECTION_CHARS`.
  - Tiêu đề khớp `SKIP_HEADING = r"tóm tắt|từ vựng|thuật ngữ|bài tập|câu hỏi|ôn tập|mục tiêu|bước tiếp"` (không phân biệt hoa thường).
  - Hơn 60% ký tự nằm trong khối ```.
  - Mọi dòng không rỗng, trừ dòng tiêu đề, đều bắt đầu bằng `-`, `*` hoặc `số.`, và mỗi dòng ≤ 80 ký tự.
- `pick_visualizer(section: str) -> str`, xét theo thứ tự:
  1. `"tensor_explorer"` nếu `TENSOR = r"shape|reshape|transpose|stride|broadcast"` khớp ≥ 2 lần.
  2. `"slider_plot"` nếu khớp `SLIDER = r"sigmoid|tanh|learning rate|tốc độ học|thanh trượt|\b[a-z]\s*\*\s*x\b"`.
  3. Còn lại là `"flow_replay"`.
- `plan_visuals(answer: str) -> list[tuple[str, str]]`
  - Trả `[]` nếu `len(answer) < MIN_LESSON_CHARS`.
  - Ngược lại: tối đa `MAX_VISUALS` cặp `(section, vid)` đầu tiên, chỉ lấy các mục có `should_draw` là True.

**`chat_capability.py`:**
- Import từ `deeptutor.agents.chat.chat_visuals`. Bỏ `TENSOR`, `FUNCTION` và `pick_visualizer` cũ.
- `attach_visualization(context, stream, section, vid)`: giữ nguyên cơ chế. Chỉ đổi thông điệp thành "Tạo một hình {vid} minh họa đúng khái niệm trong đoạn bài giảng dưới đây; mọi số lấy từ đoạn này; caption tiếng Việt ngắn.", sau đó là `--- ĐOẠN ---\n{section[:6000]}`.
- `ChatCapability.run`:
  1. Ngay sau khi pipeline chat chạy xong, lưu `turn = context.runtime.model_turn`.
  2. Gọi `attach_visualization` lần lượt cho từng cặp từ `plan_visuals`, gom các envelope khác `None`.
  3. Trong `finally`: đặt lại `context.runtime.model_turn = turn`.
  4. Nếu có envelope: `payload = {**envs[0], **payload, "visualizations": envs}`.

- [ ] **Step 1: Viết test:**
  - `test_split_by_headings`: `"intro\n## A\n" + "x"*500 + "\n## B\n" + "y"*500` ra 2 phần; phần 1 bắt đầu bằng `"intro"` và chứa `"## A"`.
  - `test_split_no_heading`: không có tiêu đề → `[answer]`.
  - `test_should_draw_skips`: các mục sau cho False: tiêu đề `## Từ vựng`; mục toàn code; mục toàn gạch đầu dòng ngắn. Đoạn văn 500 ký tự cho True.
  - `test_pick`: `"reshape ... shape ..."` → tensor; `"sigmoid với a*x+b"` → slider; `"softmax: trừ max rồi exp, đạo hàm, gradient"` → flow.
  - `test_plan_limits`:
    - Câu trả lời < 600 ký tự → `[]`.
    - 6 mục hợp lệ → đúng 4 cặp.
    - `## Tóm tắt` cùng 2 mục hợp lệ → 2 cặp.
- [ ] **Step 2:** `python3 -m pytest tests/test_chat_visuals.py -q` → FAIL.
- [ ] **Step 3:** Viết `chat_visuals.py`, sửa `chat_capability.py`, thêm mount.
- [ ] **Step 4:** `python3 -m pytest tests -q` → pass. Sau `up -d`, chạy `docker compose exec -T deeptutor python -c "import deeptutor.agents.chat.capability"` → không có lỗi import.
- [ ] **Step 5:** Commit `feat(chat): mỗi mục khái niệm một hình, giữ model_turn của lượt chat`.

### Task 4: Giao diện vẽ nhiều hình

**Files:**
- Modify: `scripts/deeptutor_patch_web.py`. Chỉ sửa chuỗi thay thế của EDIT thứ hai.
- Regenerate: `deeptutor/patches/web/5454-746680216bf107de.js`
- Test: `tests/test_deeptutor_patch_web.py`

Trong chuỗi thay thế của EDIT 2, đổi `(0,r.jsx)(eQ,{result:N})` thành đoạn dưới, viết liền một dòng:
```js
...(Array.isArray(w?.metadata?.visualizations)&&w.metadata.visualizations.length
  ?w.metadata.visualizations.map((v,n)=>{let x=(0,et.Pz)(v);return x?(0,r.jsx)(eQ,{result:x},"v"+n):null})
  :[(0,r.jsx)(eQ,{result:N},"v0")])
```

- [ ] **Step 1: Viết test.** Dựng chuỗi giả chứa đúng hai chuỗi gốc của `EDITS`, rồi gọi `patch()`. Kiểm tra:
  - Kết quả chứa `visualizations.map(` và `(0,et.Pz)(v)`.
  - Gọi `patch` lần thứ hai → `SystemExit`.
- [ ] **Step 2:** Chạy test → FAIL.
- [ ] **Step 3:** Sửa `EDITS`, rồi sinh lại chunk theo `patches/README.md`:
  1. Gỡ dòng mount chunk.
  2. `up -d`.
  3. Chạy script.
  4. Gắn lại dòng mount.
  5. `up -d`.
- [ ] **Step 4:** `python3 -m pytest tests -q` → pass. `node --check deeptutor/patches/web/5454-746680216bf107de.js` → không có lỗi cú pháp.
- [ ] **Step 5:** Commit `feat(web): hiện nhiều hình trong một tin nhắn`.

### Task 5: Luật dạy — chia mục `##`, thôi tự vẽ mermaid

**Files:**
- Modify: `scripts/deeptutor_sync.py`. Trong `RULES`, thay hai dòng bắt đầu bằng "Hình là việc chủ động" và "Hình tương tác" bằng một dòng:
  > Chia mỗi bài giảng thành các mục `## <tên khái niệm>`, mỗi mục một khái niệm (trả lời trước rồi giải thích); hệ thống tự gắn một hình tương tác ngay dưới bài giảng cho từng mục (flow_replay cho quy trình/luồng, tensor_explorer cho tensor/shape, slider_plot cho hàm có tham số), nên bạn không tự vẽ ```mermaid hay ```ggbscript, không tự gọi submit_visualization và không bảo người học chuyển chế độ Visualize.
- Modify: `tests/test_deeptutor_sync.py::test_rules_ask_for_visuals`:
  - assertIn: `## <tên khái niệm>`, `flow_replay`, `tensor_explorer`, `slider_plot`, `trả lời trước`, `submit_visualization`, `không bảo người học chuyển chế độ Visualize`.
  - assertNotIn: `classDef`, `MỖI câu trả lời`.
  - Giữ giới hạn ≤ 10 dòng.

- [ ] **Step 1:** Sửa test → chạy → FAIL.
- [ ] **Step 2:** Sửa `RULES` → `python3 -m pytest tests -q` → pass.
- [ ] **Step 3:** Commit `feat(tutor): luật dạy chia mục ##, hình tự gắn thay mermaid`. Ở lần `tick` sau, `ensure_journal` sẽ tự ghi lại journal.

### Task 6: Ghi chú có ảnh SVG

Đã kiểm: DeepTutor chỉ xoá `turn_events` khi xoá chính lượt đó (`services/session/sqlite_store.py:2570`), không dọn theo thời gian. Vì vậy đọc ở lúc "xong bài" là đủ, không cần bản chép dự phòng `hinh/*.json` mà spec nêu.

**Files:**
- Create: `deeptutor/visualizers/flow_replay/export-svg.js`. CLI: đọc payload JSON từ stdin, in ra `toSvg(model, layout(model), frame(model, steps.length), {static:true})`. Nếu `normalize` lỗi thì exit 1 kèm thông điệp. Thêm `"export-svg.js"` vào `SKIP` của `scripts/visualizers_install.py` để không đóng file này vào zip.
- Create: `scripts/flow_figures.py`
- Modify: `scripts/ghi_chu_gemini.py`, `scripts/deeptutor_sync.py`
- Test: `tests/test_flow_figures.py`; mở rộng `tests/test_ghi_chu_gemini.py` và `tests/test_deeptutor_sync.py`

**Interfaces:**
- `flow_figures.collect(db: Path, session_id: str, upto_id: int) -> list[dict]`
  - Mở DB ở chế độ `mode=ro`.
  - Join `turns` (lọc `session_id` và `assistant_message_id < upto_id`) với `turn_events` (`type='result'`). Sắp theo `turns.created_at` rồi `seq`.
  - Với mỗi `metadata_json`: có `visualizations` thì lấy các phần tử có `render_type == "flow_replay"`; không có thì xét envelope phẳng.
  - Trả về list các `payload.data`.
- `flow_figures.export(payloads: list[dict], out_dir: Path, node: str = "node") -> list[dict]`
  - Với mỗi payload: `redact()` các chuỗi, chạy `node export-svg.js`, ghi `out_dir/flow-<n>.svg` (n đánh từ 1).
  - Trả về `[{"file": "hinh/flow-<n>.svg", "title": ..., "caption": ...}]`.
  - Không có `node` (`FileNotFoundError`) hoặc payload lỗi (exit ≠ 0): in cảnh báo ra stderr, bỏ qua hình đó, không ném lỗi.
- `ghi_chu_gemini.build_prompt(lesson_id, chat_md, today, figures=())`
  - Trong yêu cầu `bai_giang`, thay cụm "và sơ đồ mermaid quan trọng" bằng "; chèn mỗi ảnh ở mục HÌNH đúng chỗ khái niệm của nó bằng `![caption](file)`".
  - Có `figures` thì nối thêm mục `--- HÌNH ---`, mỗi dòng `file | title | caption`.
- `ghi_chu_gemini.run(..., figures=())`: truyền thẳng sang `build_prompt`.
- `deeptutor_sync.tick`: ngay trước `make_notes`, tính `figs = export(collect(db, sid, msg_id), root/"lessons"/lesson/"hinh")`, rồi truyền `figures=figs`. `hinh/` nằm trong `lessons/<lesson>` nên được commit cùng.

- [ ] **Step 1: Viết test:**
  - `flow.test.js` → `export-svg CLI`: `child_process.execFileSync("node", ["export-svg.js"], {input: example})` cho ra chuỗi bắt đầu bằng `<svg`, có `</svg>` và có caption.
  - `test_collect_reads_visualizations`: tạo DB tạm có bảng `turns`/`turn_events` với đúng cột thật.
    - Một lượt có `visualizations` = [tensor, flow, flow] → ra 2 payload flow, đúng thứ tự.
    - Lượt có `assistant_message_id ≥ upto_id` → bị loại.
  - `test_export_skips_without_node`: `node="khong-co-node"` → trả `[]`, không ném lỗi.
  - `test_export_writes_svg` (`skipUnless(shutil.which("node"))`): 1 payload → có `flow-1.svg`, nội dung chứa `<svg`.
  - `test_prompt_lists_figures` (trong `test_ghi_chu_gemini.py`): `build_prompt(..., figures=[{"file":"hinh/flow-1.svg","title":"T","caption":"C"}])` chứa `--- HÌNH ---` và `hinh/flow-1.svg`, không chứa `mermaid`.
  - Test `tick` có sẵn trong `test_deeptutor_sync.py`: thêm bảng `turns`/`turn_events` rỗng vào fixture DB; test vẫn phải pass khi không có hình.
- [ ] **Step 2:** Chạy test → các test mới FAIL.
- [ ] **Step 3:** Viết code.
- [ ] **Step 4:** `node --test deeptutor/visualizers/` và `python3 -m pytest tests -q` → pass.
- [ ] **Step 5:** Commit `feat(notes): ảnh SVG flow_replay trong bai-giang.md`.

### Task 7: Triển khai + kiểm trong DeepTutor thật

**Files:**
- Modify: `deeptutor/patches/README.md`. Thêm dòng bảng cho `chat_visuals.py` và mục "Mỗi khái niệm một hình". Ghi chi phí: mỗi hình thêm khoảng 2 lần gọi model, tối đa 4 hình ≈ 8 lần cho một câu trả lời.
- Modify (chỉ khi bước đo buộc đổi cách tách): `docs/superpowers/specs/2026-12-12-flow-replay-design.md`

- [ ] **Step 1: Cài đặt và nạp lại.**
  1. `python3 scripts/visualizers_install.py flow_replay` → báo đã cài.
  2. `cd deeptutor && docker compose up -d deeptutor` → healthy.
  3. `python3 scripts/deeptutor_sync.py` → in `journal updated`.
- [ ] **Step 2: Đo `##`.** Trong DeepTutor (dùng Chrome devtools), hỏi 3 câu giảng: softmax ổn định, gradient descent, reshape/transpose. Kỳ vọng: ít nhất 2/3 câu trả lời có mục `##`. Nếu không đạt thì DỪNG và báo người học, vì phải đổi sang cách (b) theo spec.
- [ ] **Step 3: Kiểm hình.** Với một câu trả lời có ≥ 2 mục, kiểm tra:
  - Có ≥ 2 hình; mỗi iframe cao đúng, không có thanh cuộn thừa.
  - Hình chỉ chạy khi cuộn tới, rồi dừng ở bước cuối.
  - `flow_replay` không có nút "hỏi gia sư".
  - Lời giảng hiện đầy đủ.
  - Sau Ctrl+Shift+R, tải lại phiên vẫn thấy đủ hình.
  Chụp ảnh.
- [ ] **Step 4: Kiểm trí nhớ.**
  1. Mở `chat_history.db` (`mode=ro`), lấy dòng assistant mới nhất có hình.
  2. `metadata_json.model_turn.messages[0].content` phải là câu hỏi thật, không bắt đầu bằng "Tạo một hình".
  3. Hỏi tiếp "ý thứ hai bạn vừa nói là gì?" → gia sư trả lời đúng.
- [ ] **Step 5: Ghi thời gian.** Đo số giây từ lúc lời giảng xong tới lúc hình cuối hiện, và ghi lại trong lúc đó có gửi được câu tiếp không. Nếu bị khoá quá 30 giây thì ghi vào ledger và báo người học. Không tự giảm `MAX_VISUALS`.
- [ ] **Step 6: Kiểm xuất ghi chú.** Dùng `python3 -c` gọi `flow_figures.collect` rồi `export`, ghi ra scratchpad, không ghi vào `lessons/`. Kỳ vọng: có ít nhất 1 SVG, mở bằng Chrome thấy giống khung cuối của hình trong chat.
- [ ] **Step 7:** Cập nhật README rồi commit `docs: flow_replay + mỗi khái niệm một hình`. Trước khi commit chạy `git diff --cached | grep -nE 'AIza|@gmail|/home/'` → không có dòng nào.
