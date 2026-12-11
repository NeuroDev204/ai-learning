# Bản vá DeepTutor 1.7.5 (ai-learning)

Mục tiêu: bài giảng trong chat thường tự có hình tương tác (`tensor_explorer`, `slider_plot`) ngay bên dưới, không phải đổi sang chế độ Visualize.

| File | Gắn đè lên (docker-compose.yml) | Làm gì |
|---|---|---|
| `chat_capability.py` | `/app/deeptutor/agents/chat/capability.py` | Chat chạy như gốc; nếu câu trả lời là bài giảng (≥ 600 ký tự) về tensor/shape hoặc hàm có tham số thì chạy thêm một bước Visualize và gắn hình vào result của lượt. Lỗi ở bước hình không làm hỏng bài giảng. |
| `web/5454-746680216bf107de.js` | `/app/web/.next/static/chunks/…` | Giao diện vẽ hình cho cả tin nhắn `chat` (gốc chỉ `visualize`) và hiện lời giảng phía trên hình. |

- Tạo lại chunk web: gỡ dòng mount chunk trong `docker-compose.yml`, `docker compose up -d`, chạy `python3 scripts/deeptutor_patch_web.py`, gắn lại dòng mount.
- Nâng cấp DeepTutor: tên chunk và mã gốc có thể đổi. Script báo "Không thấy đúng 1 chỗ cần vá" thì phải dò lại; `chat_capability.py` cần so với `agents/chat/capability.py` bản mới.
- Trình duyệt giữ chunk cũ rất lâu (immutable cache): sau khi đổi bản vá, tải lại trang bằng Ctrl+Shift+R.
- Mỗi bài giảng có hình tốn thêm ~2 lần gọi model; gói Gemini miễn phí có thể báo 429 khi chat dồn dập, lúc đó lượt đó chỉ thiếu hình.
