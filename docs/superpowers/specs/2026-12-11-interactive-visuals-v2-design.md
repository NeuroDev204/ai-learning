# Hình tương tác v2: nâng cấp bằng cc-skills — thiết kế

Nối tiếp `2026-12-11-interactive-visuals-design.md` (v1: luật `RULES` vẽ mermaid / nhắc chế độ Visualize, Archify cho Claude). Bản này **nâng cấp những gì v1 đã dựng**, dùng repo `kv0906/cc-skills` làm nguồn skill và nguyên tắc thiết kế.

## Vì sao
Người học (chưa có nền tảng AI, học bằng tiếng Việt) thấy bài giảng thiếu **chart và diagram tương tác được**. v1 mới chỉ bật các khả năng có sẵn; chưa có gì được làm riêng cho bài học, và Gemini `gemini-3.5-flash-lite` phải tự viết cả trang HTML nếu muốn có thanh trượt — dễ lỗi.

## Mục tiêu / không mục tiêu / anti-goal
- Mục tiêu:
  1. Trong DeepTutor, có chart tương tác **ổn định** cho các khái niệm lặp lại nhiều ở phase 01: tensor (shape/stride/reshape/transpose) và hàm số có tham số (đạo hàm, learning rate, sigmoid, rank k…). Gemini chỉ điền dữ liệu, không viết code hiển thị.
  2. Bên Claude: thêm skill diagram tương tác của cc-skills cạnh Archify, có quy tắc chọn công cụ rõ ràng.
  3. Luật dạy của gia sư Gemini học thêm vài nguyên tắc giải thích từ `explain-to-me`.
- Không làm: đưa nguyên skill cc-skills vào DeepTutor (đó là hướng dẫn cho agent kiểu Claude, không thêm khả năng vẽ cho Gemini); visualizer cho mọi khái niệm (chỉ 2 cái đầu); đổi quy trình "xong bài"; sửa `upstream/`; OpenUI.
- Anti-goal: hình sai kiến thức; visualizer chạy lỗi khiến chat hỏng; tăng mạnh token của mọi lượt chat; thêm thứ phải bảo trì mà người học không dùng.

## Ràng buộc (đã kiểm tra trong DeepTutor 1.7.5)
- Gói visualizer tự viết: thư mục có `visualizer.json`, `index.html`, `renderer.js`, `renderer.css`; nhập dạng **zip** qua API `POST .../visualizers/import` (router `api/routers/visualizers.py`, hàm `install_archive`); lưu ở `data/user/visualizers/<id>/`, bật/tắt ở `data/user/settings/visualizers.json`. Chỉ khai báo, không được có Python.
- Renderer chạy trong iframe sandbox **chỉ có script, không có mạng**: không CDN, không thư viện tải ngoài. Dùng JS thuần + SVG/canvas.
- Host gửi `{type:"deeptutor:visualization:render", schema_version:"deeptutor.visualization/v1", renderer, payload, presentation, interaction}`; renderer có thể gửi `deeptutor:visualization:resize` (chiều cao) và `deeptutor:visualization:prompt` (câu hỏi gợi ý cho chat).
- `payload_schema` là JSON Schema nội bộ (không `$ref` ra ngoài); host kiểm payload trước khi vẽ.
- `data/` của DeepTutor là volume gắn từ `deeptutor/data` → visualizer đã nhập vẫn còn sau khi tạo lại container.
- Visualize là **chế độ riêng** trong chat (không phải tool của chat thường), cần model hỗ trợ tool calling; agent chọn visualizer theo `description`, `subjects`, `intents`, `prompt` trong manifest.
- Repo công khai: nguồn visualizer commit được; không key/email/đường dẫn `/home/...`.
- Skill cc-skills cài cho Claude nằm ở `.claude/skills/` (đã gitignore); một số skill trong cc-skills không kèm license → chỉ cài cục bộ, không commit lại.
- Máy có Node 22 (dùng `node --test` cho logic JS, không thêm dependency).

## Các cách đã cân nhắc
- A. Chỉ thử cái có sẵn (Visualize mode `chartjs`/`geogebra`/`html`): rẻ nhất, nhưng thanh trượt phụ thuộc Gemini tự viết HTML.
- B. Gói visualizer riêng cho DeepTutor: ổn định, Gemini chỉ điền JSON; tốn công viết một lần.
- C. Cài `interactive-diagram` (React Flow) cho Claude: sơ đồ luồng có mũi tên chạy; trùng một phần với Archify, cần npm khi build.
- **Người học chọn: kết hợp A + B + C**, theo thứ tự ở dưới, để nâng cấp hệ thống hiện có chứ không làm hệ mới.

## Thiết kế

### L1 — Đo mốc (trước khi xây)
Chạy thử bài 12 trong DeepTutor (Task 2 của plan v1): chat thường (mermaid) và chế độ Visualize (`chartjs`, `geogebra`, `html`). Ghi 3–5 dòng vào spec này: cái gì hiện được, cái gì lỗi/xấu. Kết quả dùng để chỉnh payload của L2, không chặn L2.

Đã kiểm (2026-12-11): `deeptutor_cli run visualize "Vẽ chart đường của hàm sigmoid..."` với `gemini-3.5-flash-lite` → model gọi `submit_visualization`, payload `chartjs` được nhận (5.5k token). Tool calling chạy được, nên L2 không bị chặn bởi model.

Mốc L1 đo bằng CLI (Task 1 plan v2):
- `geogebra` **chưa cài** ("Visualizer 'geogebra' is unavailable"; có sẵn: svg, mermaid, mindmap, chartjs, html…). Agent tự lùi về `html`, trượt kiểm tra HTML 2 lần rồi mới qua: 33.2k token cho một đồ thị có thanh trượt.
- `html` (lưới tensor bấm được): trượt kiểm tra 1 lần ("controls need labels"), lần 2 qua: 16.8k token.
- Chat thường: gia sư trả khối mermaid `graph TD` đúng luồng shape qua self-attention (6.5k token).
- Kết luận: thanh trượt/lưới tensor qua `html` chạy được nhưng tốn 3–5 lần token và mỗi lần ra một kiểu → đúng lý do làm `slider_plot`/`tensor_explorer`. `RULES` bỏ nhắc `geogebra` (không có sẵn; `slider_plot` thay vai trò). *Quyết định của người thiết kế:* nếu agent không tự chọn visualizer riêng, người học gọi đích danh trong câu hỏi ("dùng tensor_explorer…") — host có hỗ trợ chọn visualizer theo yêu cầu (`_requested_visualizer`); không đổi model.

### L2 — Hai visualizer riêng (DeepTutor)
Nguồn đặt trong repo: `deeptutor/visualizers/<id>/` (commit được). Mỗi gói tuân **nguyên tắc tương tác lấy từ cc-skills** (`show-me`, `interactive-diagram`): mỗi hình trả lời một câu hỏi; có chú thích (legend); nhãn tiếng Việt, thuật ngữ tiếng Anh giữ kèm giải thích ngắn, ví dụ "stride (bước nhảy trong bộ nhớ)"; điều khiển dùng được bằng bàn phím; tôn trọng `prefers-reduced-motion`; không tràn ngang trên màn hình hẹp; một dòng chú thích nói hình cho thấy gì.

1. **`tensor_explorer`** — câu hỏi nó trả lời: "phần tử này nằm ở đâu trong bộ nhớ, và reshape/transpose đổi gì?"
   - Payload (Gemini điền): `shape` (1–4 chiều, mỗi chiều 1–8), `caption` (tiếng Việt), tuỳ chọn `values` (mảng phẳng, mặc định 0..n-1), `highlight` (một multi-index), `title`.
   - Hiển thị: tensor dạng lưới (3D/4D thành các lát cạnh nhau) và hàng bộ nhớ phẳng bên dưới; bấm một ô → tô ô đó ở cả hai, hiện multi-index, `strides`, và offset = Σ index_k × stride_k.
   - Tương tác: ô nhập shape mới (chỉ chấp nhận khi tích không đổi, báo lỗi tiếng Việt nếu sai); nút transpose/hoán vị chiều (stride đổi theo, bộ nhớ giữ nguyên — thể hiện "view" vs "copy" bằng chữ chú thích); nút "hỏi gia sư" gửi `deeptutor:visualization:prompt`.
   - Đúng kiến thức phải khớp NumPy row-major (C-order): strides tính theo số phần tử (không nhân itemsize), transpose = hoán vị shape và strides.
2. **`slider_plot`** — câu hỏi: "đổi tham số này thì đồ thị đổi thế nào?"
   - Payload: `expr` (biểu thức theo `x` và tên tham số), `params` (1–4 cái: `name`, `label`, `min`, `max`, `step`, `value`), `x_range`, tuỳ chọn `y_range`, `compare_expr` (đường thứ hai, ví dụ đạo hàm), `caption`.
   - Biểu thức: **tự parse, cấm `eval`/`new Function`**. Hỗ trợ `+ - * / ^`, ngoặc, số, `x`, tên tham số, hàm `sin cos tan exp log sqrt abs tanh sigmoid relu max min`, hằng `pi e`. Biểu thức sai → hiện lỗi tiếng Việt, không vẽ bừa.
   - Hiển thị: SVG, trục có số, mỗi tham số một thanh trượt có giá trị hiện tại; kéo thì vẽ lại ngay; điểm không xác định (log âm, chia 0) bị ngắt đường, không nối.
3. Cài đặt: script trong repo đóng zip từng gói và nhập qua API, rồi bật nó (người làm chọn cách gọi API; phải chạy lại được nhiều lần mà không lỗi).
4. Kiểm thử: logic thuần (strides/offset/reshape/transpose; parser + tính giá trị) tách thành module, có `node --test`; mỗi gói có một payload mẫu và một lần thử sống trong chế độ Visualize trước khi coi là xong.

### L3 — Diagram bên Claude
- Cài từ cc-skills vào `.claude/skills/` (cục bộ, gitignore sẵn): `interactive-diagram` và `show-me`. Kiểm tra trước file lạ ở đích; đọc SKILL.md và script trước khi cài (cc-skills không có installer).
- `interactive-diagram` có đoạn dành cho Amp ("Painter"): bỏ qua phần đó khi dùng trong Claude Code; không sửa file skill.
- Quy tắc chọn công cụ, ghi một dòng vào `CLAUDE.md`: sơ đồ nhanh trong chat → `show-me`; trang giải thích → Archify; sơ đồ luồng có mũi tên chạy → `interactive-diagram`; hình có thanh trượt/chart → visualizer DeepTutor. Kết quả HTML vẫn lưu `lessons/<id>/hinh/` và grep `/home/`, email, key trước khi lưu (như v1).
- Thử một lần: diagram luồng shape tensor qua attention (bài 12) bằng `interactive-diagram`, một file HTML chạy offline.
- *Quyết định của người thiết kế:* `npm install` (React Flow) chạy trong thư mục build tạm **ngoài repo** (scratchpad), không thêm `package.json` vào repo. File HTML kết quả được commit vào `lessons/<id>/hinh/` như v1: nó gồm code Claude tự viết theo hướng dẫn của skill (không chép nguyên văn từ `references/` của skill không license) và bản đóng gói React Flow (MIT, giữ dòng license trong file).

### L4 — Luật dạy của gia sư
- Thêm vào `RULES` (`scripts/deeptutor_sync.py`) tối đa 2 dòng: (a) nguyên tắc từ `explain-to-me`: câu trả lời trước rồi mới giải thích, mỗi khái niệm dùng một tên gọi nhất quán, khi so sánh đời thường thì nói giới hạn của phép so sánh; (b) trong chế độ Visualize, ưu tiên `tensor_explorer` cho tensor và `slider_plot` cho hàm có tham số.
- Giữ cấu trúc dạy hiện có (từng phần, dừng chờ, hỏi ôn) — `explain-to-me` nói "đừng biến mọi câu trả lời thành bài giảng/quiz"; ở đây luật dạy của repo thắng.
- Test: tên hai visualizer có trong `RULES`; `RULES` ≤ 10 dòng.

### Thứ tự
L1 → L4 (nhỏ) → L2 `tensor_explorer` → L2 `slider_plot` → L3. Mỗi lớp commit riêng; push theo quyết định của người học.

## Để người làm quyết
- Cách gọi API import/enable (curl hay Python), tên script.
- Bố cục chi tiết, màu, kích thước; cấu trúc file JS bên trong gói.
- Ngữ pháp parser cụ thể (miễn đủ danh sách trên và không `eval`).
- Nếu L1 cho thấy `geogebra` có sẵn đã đủ tốt cho hàm có tham số: có thể dừng `slider_plot`, ghi lý do vào spec.

## Rủi ro
- Gemini điền payload sai schema → host từ chối; giữ schema nhỏ, `prompt` trong manifest ghi ví dụ.
- Visualizer tự viết có bug kiến thức (stride, offset) → test `node --test` so với kết quả NumPy chạy tay.
- Nâng cấp DeepTutor đổi giao thức visualizer → phiên bản đang ghim `1.7.5`; nâng cấp phải thử lại hai gói.
- Skill cc-skills không license → không commit lại vào repo công khai.
