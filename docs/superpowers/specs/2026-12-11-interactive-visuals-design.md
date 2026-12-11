# Hình tương tác cho bài giảng — thiết kế ngắn

## Vì sao
Bài giảng chỉ có chữ + code. Người học muốn *thấy* khái niệm: chart đổi theo thanh trượt, sơ đồ luồng bấm vào được (ví dụ rank k của SVD, shape tensor qua attention).

## Mục tiêu / không mục tiêu
- Mục tiêu: khi học hằng ngày trong DeepTutor, gia sư tự vẽ hình tương tác cho khái niệm cần hình; khi người học gọi, Claude dùng Archify làm sơ đồ luồng hoặc trang giải thích đẹp cho bài khó.
- Không làm: OpenUI (sinh UI app, không sinh hình minh họa kiến thức); gói visualizer tự viết cho DeepTutor (chỉ cân nhắc nếu loại có sẵn không đủ); sửa `upstream/`; đổi quy trình `xong bài`.
- Anti-goal: tốn lượt Claude cho mọi bài; hình đẹp nhưng sai kiến thức; một file hình làm kẹt `xong bài`.

## Các cách đã cân nhắc
- A. Chỉ Archify (Claude Code): sơ đồ đẹp nhưng tốn Claude, nằm ngoài DeepTutor, không làm widget thanh trượt.
- B. Chỉ công cụ `visualize` của DeepTutor: rẻ, hiện ngay trong chat; chất lượng Gemini flash-lite chưa rõ.
- **C (người học chọn): kết hợp.** B cho học hằng ngày (kể cả widget thanh trượt), A cho sơ đồ luồng / trang giải thích khi người học gọi.

## Kết quả điều tra (2026-12-11)
- Chat DeepTutor có công cụ `visualize` (`/app/deeptutor/visualizers/`, `agents/visualize/`). Loại có sẵn: `svg`, `mermaid`, `mindmap`, `chartjs`, `html`, `geogebra`, `manim_image`, `manim_video`.
- `visualize` **không** phải công cụ của chat thường: nó là một chế độ riêng (cạnh Deep Research), bật theo từng tin nhắn, cần model hỗ trợ tool calling. Chat thường hiển thị được khối ```mermaid. Vì vậy `RULES`: mermaid vẽ ngay trong chat; thanh trượt/chart thì gia sư nhắc người học chuyển sang chế độ Visualize.
- `book/blocks/interactive|concept_graph|figure` thuộc tính năng Book, không phải chat.
- Archify vẽ 10 loại sơ đồ (kiến trúc, luồng, dataflow, sequence…) và trang giải thích; không làm widget điều khiển phép tính. Mặc định nó *gợi ý* làm trang trong mọi chat (`offer`).
- Máy này: DeepTutor mới, chưa có key Gemini, KB trống, chưa có timer `ai-learning-sync` (file unit không nằm trong repo).

## Thiết kế
0. **Chuẩn bị DeepTutor máy này:** người học nhập key Gemini trong UI; tạo KB `ai-learning` từ `/app/curriculum`; tạo `ai-learning-sync.service` + `.timer` (systemd user, mỗi phút) chạy `scripts/deeptutor_sync.py`.
1. **B:** thêm một dòng vào `RULES` (`scripts/deeptutor_sync.py`): khái niệm có tham số kéo được → `geogebra`/`html`; số liệu → `chartjs`; luồng/các bước → `mermaid`; không vẽ khi không cần. Journal tự ghi lại nhờ `ensure_journal`. Thử trên bài 12.
2. **A, cài Archify chỉ cho repo này** (đề xuất; người học xác nhận trước khi chạy `npx`). Thư mục skill được thêm vào `.gitignore`. Thêm `[archify explainer: on-demand]` vào `CLAUDE.md` để Archify không tự gợi ý.
3. **Dùng A cho:** sơ đồ luồng và trang giải thích. Thử đầu tiên: trang giải thích SVD (bài 11, đã có code để đối chiếu).
4. **Nơi lưu hình A:** `lessons/<id>/hinh/*.html`, link từ `bai-giang.md`. Grep `/home/`, email, key **trước khi** lưu vào `lessons/`, vì `xong bài` tự commit cả thư mục bài và `commit_push` từ chối khi `redact()` đổi diff.

## Để người làm quyết
- Cách bật `visualize` trong chat (tự động hay phải bật trong UI) — kiểm tra lúc thử bài 12.
- Nếu B cho hình quá kém: hoàn tác dòng `RULES`, chỉ dùng A.

## Rủi ro
- Hình sai kiến thức: đối chiếu với code đã chạy của bài.
- `npx` tải code ngoài vào máy: chỉ chạy sau khi người học xác nhận.
- Hình B nằm trong DB chat của DeepTutor, không vào repo; `nhat-ky-chat.md` có thể chỉ giữ phần chữ.
