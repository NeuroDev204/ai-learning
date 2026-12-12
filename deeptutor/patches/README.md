# Bản vá DeepTutor 1.7.5 (ai-learning)

Mục tiêu: bài giảng trong chat thường tự có hình tương tác (`flow_replay`, `tensor_explorer`, `slider_plot`) ngay bên dưới, không phải đổi sang chế độ Visualize.

| File | Gắn đè lên (docker-compose.yml) | Làm gì |
|---|---|---|
| `chat_capability.py` | `/app/deeptutor/agents/chat/capability.py` | Chat chạy như gốc; nếu câu trả lời là bài giảng (≥ 600 ký tự) thì chạy thêm một bước Visualize cho đúng một mục trọng tâm (người học chọn: mỗi câu trả lời một hình) và gắn các hình vào result của lượt; `model_turn` của lượt chat được giữ nguyên. Lỗi ở bước hình không làm hỏng bài giảng. |
| `chat_visuals.py` | `/app/deeptutor/agents/chat/chat_visuals.py` | Python thuần: cắt bài giảng theo mục, chọn mục nào vẽ và dùng visualizer nào (có test trong `tests/test_chat_visuals.py`). |
| `web/5454-746680216bf107de.js` | `/app/web/.next/static/chunks/…` | Giao diện vẽ hình cho cả tin nhắn `chat` (gốc chỉ `visualize`) và hiện lời giảng phía trên hình. |
| `visualizers/flow_replay/` (không phải bản vá) | cài bằng `python3 scripts/visualizers_install.py flow_replay` | Visualizer mới: luồng các bước chạy tự động khi cuộn tới, dừng ở bước cuối, không có nút hỏi gia sư. Cài lại sau khi sửa. |
| `provider_runtime.py` | `/app/deeptutor/services/config/provider_runtime.py` | Ô API key nhận `k1,k2,k3`: tách theo dấu phẩy thành danh sách, rồi `KeyPool` có sẵn của DeepTutor xoay vòng (nghỉ 60 giây sau 2 lần 429). |
| `visualize_tool.py` | `/app/deeptutor/visualizers/tool.py` | Tool `submit_visualization`: `title`, `description`, `alt_text` thành tuỳ chọn. Model flash-lite hay quên `title` nên tool từ chối cả 4 vòng và bài không có hình. Tạo lại: gỡ dòng mount, `docker compose up -d`, `python3 scripts/deeptutor_patch_tool.py`, gắn lại. |

- Tạo lại chunk web: gỡ dòng mount chunk trong `docker-compose.yml`, `docker compose up -d`, chạy `python3 scripts/deeptutor_patch_web.py`, gắn lại dòng mount.
- Nâng cấp DeepTutor: tên chunk và mã gốc có thể đổi. Script báo "Không thấy đúng 1 chỗ cần vá" thì phải dò lại; `chat_capability.py` cần so với `agents/chat/capability.py` bản mới.
- Trình duyệt giữ chunk cũ rất lâu (immutable cache): sau khi đổi bản vá, tải lại trang bằng Ctrl+Shift+R.
- Mỗi bài giảng có hình tốn thêm ~2 lần gọi model; gói Gemini miễn phí có thể báo 429 khi chat dồn dập, lúc đó lượt đó chỉ thiếu hình.

## Mỗi khái niệm một hình

- `chat_visuals.py` cắt bài giảng theo mục `##`/`###`. Mục có code, công thức toán (`$…$`, `$$…$$`) hoặc nhắc tới thuật toán luôn được vẽ (kể cả ngắn, kể cả câu đáp dưới 600 ký tự); mục thường thì bỏ nếu ngắn hoặc toàn gạch đầu dòng; mục Tóm tắt/Ôn tập/Từ vựng… không vẽ; chỉ một hình: chọn mục thuật toán trên mảng > mục có code > mục có công thức/thuật toán > mục lời đầu tiên, và gửi cả bài làm ngữ cảnh. Mục nói về thuật toán trên mảng (sắp xếp, tìm kiếm nhị phân, hai con trỏ, hoán đổi…) → `array_replay`: các cột + con trỏ i, j chuyển động từng bước (Gemini tự mô phỏng thuật toán nên có thể sai bước). Rồi chọn visualizer cho từng mục: có ≥ 2 từ khoá tensor → `tensor_explorer`, có từ khoá thanh trượt → `slider_plot`, còn lại → `flow_replay`. Tối đa `MAX_VISUALS` = 4 hình mỗi câu trả lời. Bài giảng không có mục thì cả câu trả lời là một mục (kể cả câu hỏi tiếp dài ≥ 600 ký tự cũng ra một hình).
- Chi phí: một hình thêm khoảng 2 lần gọi model cho mỗi câu trả lời. Cần nhiều key (`k1,k2,k3`, xem "Xoay key") thì mới đỡ 429.
- Sau mỗi lần đổi bản vá web hoặc visualizer, người học phải tải lại trang bằng Ctrl+Shift+R.
- Ghi chú bài: khi nói "xong bài", `scripts/deeptutor_sync.py` gọi `scripts/flow_figures.py` lấy các hình `flow_replay` và `array_replay` đã hiện trong chat và xuất thành `lessons/<id>/hinh/flow-N.svg` (`flow_replay`: khung cuối; `array_replay`: dải tối đa 6 khung: ban đầu, các lần đổi chỗ, kết quả), rồi `bai-giang.md` nhúng các SVG đó. `tensor_explorer` và `slider_plot` không xuất SVG.

## Xoay key

- Nhập `k1,k2,k3` vào ô API key của connection trong Providers. Mỗi key phải thuộc một project AI Studio khác nhau, vì Google tính hạn mức theo project.
- Tạo lại bản vá: gỡ dòng mount `provider_runtime.py`, `docker compose up -d`, chạy `python3 scripts/deeptutor_patch_py.py`, gắn lại dòng mount.
- Chỉ chat, Visualize và embedding xoay key. TTS, STT, tạo ảnh, tạo video và search vẫn dùng 1 key.
- Nút **Test connection** và **Fetch models** trong Settings gửi cả chuỗi `k1,k2,k3` như một key nên báo lỗi dù chat vẫn chạy. Cách làm: nhập 1 key, bấm Test/Fetch, rồi mới dán đủ `k1,k2,k3`.
- Nâng image DeepTutor mà quên gỡ dòng mount thì file 1.7.5 cũ đè lên file mới. Luôn chạy lại script sau khi nâng.
