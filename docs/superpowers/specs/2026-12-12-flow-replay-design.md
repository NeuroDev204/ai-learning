# flow_replay: mỗi khái niệm một hình tự chạy — thiết kế

Mở rộng `2026-12-11-interactive-visuals-v2-design.md` (đã có `tensor_explorer`, `slider_plot`, bản vá chat tự gắn **một** hình). Xoay key (để chịu được nhiều lần gọi model) đã xong ở `2026-12-12-key-rotation-design.md`.

## Vì sao
Người học (chưa có nền tảng AI, học tiếng Việt qua DeepTutor + Gemini `flash-lite`) cần thấy **dữ liệu đi qua từng bước** của quy trình: softmax ổn định, backprop, gradient descent. Hiện gia sư vẽ mermaid cho việc này, và `flash-lite` hay viết sai cú pháp. Hình hiện có chỉ phủ tensor và hàm có tham số, và chỉ một hình cho cả câu trả lời.

Người học đã chốt: không phải bấm gì hết, không cần nút "hỏi gia sư"; cái gì minh họa được đều tự có hình; **mỗi khái niệm một hình**.

## Mục tiêu / không mục tiêu / anti-goal
- Mục tiêu:
  1. Visualizer mới `flow_replay`: Gemini chỉ điền JSON (các nút, mũi tên có động từ, các bước). Hình **tự chạy từng bước** khi hiện ra rồi dừng ở bức tranh đầy đủ.
  2. Chat tách bài giảng thành các khái niệm và gắn **một hình cho mỗi khái niệm**; giao diện hiện nhiều hình trong một tin nhắn.
  3. `flow_replay` là hình mặc định cho đoạn giảng dài mà không phải tensor / hàm có tham số.
- Không làm: nút "hỏi gia sư" trong `flow_replay`; sửa `tensor_explorer` / `slider_plot` (giữ nguyên, kể cả nút hỏi gia sư của chúng); bắt Gemini viết HTML; cài visual-explainer vào đâu cả.
- Anti-goal: hình sai kiến thức (số trong hình phải lấy từ bài giảng, không tự bịa); hình lỗi làm hỏng bài giảng; chat chậm hơn hẳn; người học phải bấm mới thấy hình chạy.

## Ràng buộc (đã kiểm tra trên DeepTutor 1.7.5)
- Visualizer tự viết là thư mục có `visualizer.json` + `index.html` + `renderer.js` + `renderer.css`, cài bằng `scripts/visualizers_install.py <id>` (zip, nhúng sẵn asset vì iframe sandbox không tải được file con). Chạy trong iframe sandbox chỉ có script, không mạng, không thư viện ngoài. Chỉ khai báo, không có Python.
- Host gửi `deeptutor:visualization:render`; renderer báo `deeptutor:visualization:resize`. `payload_schema` là JSON Schema nội bộ, host kiểm trước khi vẽ.
- `_shared/player.js` (StepPlayer: `mount(container,{count,onStep,intervalMs})`, `.play()`, `.goto()`, tôn trọng `prefers-reduced-motion`) và `_shared/theme.css` dùng lại.
- Chat patch (`deeptutor/patches/chat_capability.py`, mount đè lên `agents/chat/capability.py`): sau câu trả lời gọi `attach_visualization` (chạy `AgenticChatPipeline` ở chế độ Visualize trên cùng `context`, đọc `context.metadata[VISUALIZATION_RESULT_KEY]`). Các lần gọi dùng chung một `context`, nên **các hình phải sinh tuần tự**, không song song.
- Result của lượt chat là `{**envelope, **payload}`; giao diện đọc `w.metadata` bằng `(0,et.Pz)(...)` (chuẩn hoá một envelope), vẽ bằng `eQ`. Chunk web `5454-…js` được vá bằng `scripts/deeptutor_patch_web.py` (mỗi EDIT phải khớp đúng 1 chỗ).
- Repo công khai: không key / email / `/home/…`. Không sửa `upstream/`. `deeptutor/data/` không commit.
- Node 22 có sẵn: logic JS thuần kiểm bằng `node --test`, không thêm dependency.

## Các cách đã cân nhắc
Cách tổng thể người học đã chọn: visualizer JSON-schema `flow_replay` (không phải chỉ sửa luật dạy, không phải để Gemini viết HTML `<ve-flow>`). Hai chỗ còn lại là cách làm bên trong:
- **Tách khái niệm:** (a) theo tiêu đề markdown `##`/`###` — miễn phí, xác định, nhưng phụ thuộc gia sư có dùng tiêu đề; (b) thêm một lần gọi model "liệt kê khái niệm" — luôn có danh sách nhưng thêm 1 lần gọi, và `flash-lite` có thể liệt kê sai. **Chọn (a)**; nếu đo trên câu trả lời thật thấy phần lớn không có tiêu đề thì đổi sang (b) (Việc cho người xây, mục 1).
- **Sinh hình:** tuần tự (chọn, vì dùng chung `context`) hoặc song song (cần nhân bản `context`, rủi ro lẫn metadata). Đổi lại: hình cuối hiện chậm; chấp nhận vì lời giảng đã hiện sẵn.

## Thiết kế

### 1. Visualizer `flow_replay` (`deeptutor/visualizers/flow_replay/`)
Payload (mọi chuỗi gán bằng `textContent`):
- `caption` (bắt buộc, ≤ 400), `title` (≤ 120).
- `nodes`: 2–8 phần tử `{id, label (≤ 60), value? (≤ 40), kind? ∈ input|op|output|warn}`; `id` duy nhất.
- `edges`: 1–10 phần tử `{from, to, label (≤ 24, là một động từ)}`. **Được phép có vòng** (gradient descent, vòng huấn luyện: tham số → loss → gradient → cập nhật → tham số).
- `steps`: 1–8 phần tử `{lit: [id nút], note (≤ 160, một câu tiếng Việt), values?: {id: chuỗi ≤ 40}}`.
Renderer **chịu lỗi nhẹ** thay vì báo lỗi cả hình (JSON Schema không kiểm được tham chiếu, và model không được sửa lại sau khi host đã nhận): bỏ cạnh hay id trong `lit`/`values` trỏ tới nút không có; chỉ hiện "Không vẽ được hình: …" khi còn < 2 nút hoặc không còn bước nào.

Hành vi:
- Bố cục nút theo tầng từ trái sang phải: tìm cạnh quay ngược bằng DFS theo thứ tự `nodes`, bỏ chúng khi xếp tầng (tầng = đường dài nhất tới nút), rồi vẽ cạnh quay ngược thành mũi tên cong vòng lại; nút `warn` vẽ màu cảnh báo. Logic bố cục là module JS thuần (không đụng DOM) để dùng chung cho renderer và cho xuất SVG (mục 5).
- Bước 0 = mọi thứ mờ. Bước k = nút trong `lit` của các bước 1..k đã sáng, mũi tên giữa hai nút đã sáng cũng sáng; nút mới của bước k được nhấn mạnh; `note` của bước k hiện bên dưới; `values` của bước k thay giá trị hiển thị trong nút.
- **Tự chạy khi hình vào khung nhìn** (IntersectionObserver trong iframe, ngưỡng ~50%; chạy một lần), không phải lúc tải: bài giảng dài thì hình cuối nằm dưới màn hình và sẽ chạy xong trước khi người học cuộn tới. Dùng StepPlayer `.play()`, `intervalMs` ≈ 2200, rồi **dừng ở bước cuối** (bức tranh đầy đủ). `prefers-reduced-motion`: vào thẳng bước cuối. Thanh ⏮ ◀ ⏯ ▶ vẫn có, không bắt buộc bấm. Không có nút "hỏi gia sư".
- Màu và font lấy từ `_shared/theme.css`; không chép mã nguồn từ visual-explainer (chỉ học cách trình bày: hình dẫn đầu, một hình một ý, mũi tên có động từ).
- `visualizer.json`: `priority` thấp hơn hai hình kia; `prompt` ép: số trong hình lấy từ bài giảng; mỗi mũi tên là động từ; mỗi bước một ý; kèm một ví dụ (softmax ổn định).
- `example.json` hợp lệ theo `payload_schema` (có test kiểm).

### 2. Backend (`chat_capability.py`)
- `split_concepts(answer) -> list[str]`: cắt theo dòng bắt đầu bằng `##` hoặc `###`; bỏ đoạn < `MIN_SECTION_CHARS` (400 ký tự); không có tiêu đề nào thì cả câu trả lời là một khái niệm. Giữ tối đa `MAX_VISUALS` (4) khái niệm đầu.
- `pick_visualizer(section)` (bỏ tham số `question`: câu hỏi của người học dính vào điểm của mọi đoạn nên đoạn nào cũng ra cùng một loại hình): `tensor_explorer` nếu đoạn nói về cấu trúc tensor (shape/reshape/transpose/stride/broadcast); `slider_plot` **chỉ** khi đoạn có hàm với tham số chỉnh được (sigmoid, learning rate, `a*x+b`…); mọi đoạn đủ dài còn lại, **kể cả softmax / gradient / đạo hàm / backprop nói như một quy trình**, là `flow_replay`. Cả câu trả lời < `MIN_LESSON_CHARS` (600) thì không có hình nào. *(Quyết định của mình, sau builder check: nếu giữ routing cũ thì đúng các chủ đề mẫu của spec này sẽ rơi vào `slider_plot`.)*
- **Đoạn không vẽ được thì không có hình — quyết định trước khi gọi model:** bỏ qua đoạn có tiêu đề khớp `tóm tắt|từ vựng|thuật ngữ|bài tập|câu hỏi|ôn tập|mục tiêu|bước tiếp`, đoạn mà phần lớn (> 60% ký tự) nằm trong khối code, và đoạn chỉ gồm gạch đầu dòng ngắn; các đoạn bỏ qua không tính vào giới hạn 4. *Không* dựa vào việc model "từ chối nộp": chế độ Visualize của DeepTutor (`VisualizationLoopCapability.finish_instruction`) ép model nộp lại tới hết `max_rounds` khi chưa có hình, nên từ chối chỉ tốn thêm lần gọi và có thể làm lọt chữ. *(Quyết định của mình, đã kiểm trong 1.7.5.)*
- **Giữ trí nhớ hội thoại của gia sư:** DeepTutor lưu `model_turn` (toàn bộ tin nhắn gửi model) của lượt vào dòng assistant và **phát lại nó làm lịch sử** ở lượt sau (`services/session/model_history.replay_history`). Đã kiểm DB: các lượt có hình hiện lưu `model_turn` của bước Visualize ("Tạo một hình … --- BÀI GIẢNG ---" + lời gọi `submit_visualization`), không phải câu hỏi thật + bài giảng. Với nhiều hình, chỉ bước hình cuối còn lại. `attach_visualization` phải lưu `context.runtime.model_turn` của lượt chat trước khi chạy hình và khôi phục nó trong `finally` (người xây xác nhận đúng trường lưu; kiểm bằng DB: `model_turn.messages[0]` của lượt có hình là câu hỏi thật). *(Lỗi có sẵn từ bản vá v2, bản này làm nặng hơn nên sửa luôn.)*
- **Luật dạy của gia sư** (`RULES` trong `scripts/deeptutor_sync.py`, dòng "Hình là việc chủ động…"): bỏ yêu cầu tự viết ```mermaid / ```ggbscript cho luồng và hàm có tham số, thay bằng: chia bài giảng thành các mục `##` mỗi mục một khái niệm, hình sẽ tự gắn dưới từng mục; không tự vẽ sơ đồ cho phần đó. Giữ nguyên tool `trace`/`to_mermaid` (shape_trace) vì chỉ chạy khi gia sư gọi. *(Quyết định của mình: nếu giữ thì người học thấy hai hình cho cùng một luồng, một cái có thể hỏng; cũng giúp bước tách theo `##` đáng tin hơn. Phải cập nhật test chuỗi trong `tests/test_deeptutor_sync.py`.)*
- `ChatCapability.run`: với mỗi đoạn, tuần tự: chọn visualizer → `attach_visualization` (thông điệp đổi thành "minh họa khái niệm trong đoạn dưới"). Lỗi một hình không ảnh hưởng hình khác hay lời giảng (giữ `try/except` hiện có). Result: `{**envelope_đầu, **payload, "visualizations": [envelope, …]}`; envelope đầu vẫn trải phẳng để chunk giao diện cũ (chưa tải lại) vẫn hiện được ít nhất một hình.

### 3. Giao diện (`scripts/deeptutor_patch_web.py`, thêm EDIT)
Khi `w.metadata.visualizations` là mảng có phần tử: vẽ `eQ` cho từng phần tử (qua `(0,et.Pz)`), theo thứ tự; không có thì như cũ (một hình từ `N`). Mỗi `eQ` là một iframe riêng, nên **báo chiều cao (`resize`) phải đúng cho từng iframe** — phải kiểm trong trình duyệt khi có ≥ 2 hình.

### 4. Cài đặt và dữ liệu
`scripts/visualizers_install.py flow_replay` cài vào DeepTutor đang chạy (dữ liệu ở volume `deeptutor/data`, bền qua khởi động lại). `patches/README.md` thêm hai mục: `flow_replay`; chat tách khái niệm. Ghi rõ chi phí: mỗi hình thêm ~2 lần gọi model, tối đa 4 hình ≈ 8 lần gọi / câu trả lời; cần nhiều key (đã có xoay key).

### 5. Ghi chú bài học có hình SVG cùng kiểu (người học chọn)
Gia sư thôi vẽ mermaid, nên `bai-giang.md` phải lấy hình từ `flow_replay`:
- Nguồn: kết quả lượt chat lưu trong `turn_events` (`type='result'`, `metadata_json` có `visualizations` / `render_type`) của `deeptutor/data/user/chat_history.db`, nối qua `turns.session_id`. Chỉ đọc (`mode=ro`).
- Script Node `deeptutor/visualizers/flow_replay/export-svg.js` (dùng chung module bố cục ở mục 1, không DOM, không dependency): nhận payload JSON, in ra SVG tĩnh của **bước cuối** (mọi nút sáng, giá trị cuối, caption bên dưới), cùng màu `theme.css` ghi thẳng vào thuộc tính (GitHub không áp CSS ngoài). Không dùng `<foreignObject>`; chữ escape XML.
- Bước "xong bài" (`scripts/deeptutor_sync.py` → `ghi_chu_gemini.run`): trước khi gọi Gemini, xuất mỗi payload `flow_replay` của phiên thành `lessons/<id>/hinh/flow-<n>.svg`; truyền danh sách `(n, title, caption)` vào prompt để Gemini chèn `![caption](hinh/flow-<n>.svg)` đúng chỗ trong `bai_giang` (thay câu "giữ nguyên sơ đồ mermaid" trong prompt). Không có hình nào thì như cũ.
- **Rủi ro cần đo trước:** `turn_events` bị DeepTutor dọn bớt (DB hiện chỉ còn sự kiện từ id ~2637). Nếu bài học kéo dài qua nhiều phiên và sự kiện cũ bị dọn trước lúc "xong bài", hình sẽ mất. Người xây đo quy tắc dọn; nếu mất được thì vòng `tick` của `deeptutor_sync.py` (đã chạy theo timer) chép payload `flow_replay` mới vào `lessons/<id>/hinh/flow-<n>.json` ngay khi thấy, và bước xuất đọc từ đó.

## Việc cho người xây (tự quyết, ghi lại trong plan)
1. **Đo sau khi đổi luật dạy, trước khi chốt cách tách:** đo trên câu trả lời cũ vô nghĩa vì luật mới buộc dùng `##`. Sau khi sync `RULES` mới, hỏi gia sư 3 bài giảng thật và kiểm câu trả lời có chia mục `##` không. Dưới 2/3 thì đổi sang cách (b) và cập nhật spec.
2. Thuật toán bố cục chi tiết, kích thước, animation CSS.
3. Cách chạy test của `split_concepts` / `pick_visualizer`: file patch import module DeepTutor chỉ có trong container, nên hoặc tách hàm thuần thành phần không import DeepTutor, hoặc chạy test trong container.
4. Giá trị `intervalMs`, `MIN_SECTION_CHARS`, `MAX_VISUALS` được chỉnh nếu đo thấy không hợp.

## Cách chứng minh xong (kiểm trong DeepTutor thật, không chỉ test đơn vị)
- `node --test` cho logic `flow_replay` (bố cục tầng, cạnh quay ngược, bỏ tham chiếu sai, bước sáng dần, SVG xuất ra là XML hợp lệ và escape chữ); test Python cho schema + `example.json` + `split_concepts` + chọn/bỏ qua đoạn + chèn ảnh vào ghi chú.
- Hỏi gia sư một bài có ≥ 2 mục trong DeepTutor (Chrome devtools): thấy ≥ 2 hình, mỗi hình tự chạy rồi dừng ở bước cuối, chiều cao từng iframe đúng, không có nút hỏi gia sư trong `flow_replay`, lời giảng vẫn đủ.
- Trả lời < 600 ký tự: không có hình. Khi một hình lỗi (ép payload sai): các hình khác và lời giảng vẫn hiện.
- Lượt sau một lượt có hình: gia sư vẫn nhớ câu hỏi và bài giảng trước (kiểm `model_turn` trong DB như mục 2).
- Trong lúc các hình đang sinh, ghi lại người học có gửi được câu tiếp không; nếu bị khoá lâu (> 30 giây) thì báo người học trước khi giảm `MAX_VISUALS`.

## Rủi ro đã biết
- `flash-lite` có thể điền sai số trong hình → prompt buộc lấy số từ bài giảng; chưa có cách tự kiểm tự động.
- Chunk web bị trình duyệt giữ rất lâu: sau khi vá phải Ctrl+Shift+R.
- Nâng image DeepTutor có thể làm hỏng khớp của chunk / `capability.py`: script báo lỗi rõ ràng chứ không âm thầm bỏ qua (hành vi hiện có).
