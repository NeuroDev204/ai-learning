# Chuyển gia sư sang DeepTutor + Gemini — thiết kế ngắn

## Ý định
Người học muốn giảm chi phí Claude. DeepTutor (bản gốc, image `ghcr.io/hkuds/deeptutor:1.7.5`) chạy bằng API key Gemini sẽ thay Claude Code làm gia sư chính. Ghi chú và tiến độ trong repo phải giữ nguyên định dạng như trước.

## Mục tiêu
- Học hằng ngày trong DeepTutor (http://127.0.0.1:3782), provider Gemini.
- Cuối mỗi bài, một lệnh duy nhất tạo `ghi-chu.md`, `on-tap.md`, `nhat-ky-chat.md` và đánh dấu bài xong trong `PROGRESS.md`. Lệnh này không gọi Claude.
- Truy cập DeepTutor từ mạng ngoài qua subdomain.

## Không làm
- Không viết lại DeepTutor và không sửa `upstream/`.
- Không tự động commit hay push. Người học tự xem `git diff --cached` rồi mới commit, vì repo công khai.
- Không sinh `bai-giang.md` (lựa chọn của Claude: nội dung giảng đã nằm trong nhật ký chat; có thể thêm sau).

## Điều thất bại dù script vẫn chạy
- Key Gemini, token tunnel, email hoặc đường dẫn `/home/<user>` lọt vào file được commit.
- Ghi đè ghi chú đã có.
- Trang DeepTutor lộ ra Internet mà không có đăng nhập.

## Phương án đã cân nhắc
- A. Người học tự viết ghi chú bằng tay. Không tốn tiền, không cần code, nhưng tốn công.
- B. DeepTutor giảng, Claude chốt ghi chú cuối bài. Vẫn tốn một ít tiền Claude.
- **C (đã chọn).** Một script gọi Gemini, sinh ghi chú từ file chat đã xuất. Không tốn tiền Claude, nhưng cần viết code mới.

Về truy cập từ ngoài: Tailscale (riêng tư, mỗi thiết bị phải cài app) hoặc **Cloudflare Tunnel (đã chọn)**, vào được từ trình duyệt bất kỳ nhưng bắt buộc phải có đăng nhập.

## Thiết kế
1. **Chạy DeepTutor.** Dùng `docker compose up -d` trong `deeptutor/`. Key Gemini nhập ở Settings → Providers và nằm trong `deeptutor/data/` (đã gitignore).
2. **Lấy chat ra.** Trong giao diện DeepTutor, dùng tính năng xuất chat ra Markdown (`web/lib/chat-export.ts`, định dạng `## User` / `## Assistant`). Không đọc thẳng SQLite nội bộ của DeepTutor vì định dạng đó có thể đổi giữa các phiên bản.
3. **Script `scripts/ghi_chu_gemini.py <id> <chat.md>`:**
   - Nếu `lessons/<id>/` chưa có thì gọi `scaffold()`.
   - Che dữ liệu nhạy cảm trong chat bằng `redact()` có sẵn ở `scripts/export_chat.py`, rồi ghi ra `nhat-ky-chat.md`.
   - Gửi chat đã che sang Gemini REST API (`generateContent`) qua `urllib`, không thêm dependency. Key đọc từ `GEMINI_API_KEY` trong `.env` ở gốc repo (đã gitignore). Model mặc định `gemini-2.5-flash`, đổi bằng `GEMINI_MODEL`.
   - Prompt yêu cầu viết tiếng Việt theo đúng khung hiện có: `ghi-chu.md` gồm "Trạng thái hiện tại (ngày)" và "Lỗi người học gặp"; `on-tap.md` gồm câu hỏi ôn kèm đáp án.
   - Kết quả từ Gemini cũng đi qua `redact()` trước khi ghi file.
   - Không ghi đè file đã có nội dung (file dài hơn 3 dòng, cùng quy tắc với `export_chat.py`).
   - Cuối cùng gọi `progress.py done <id>` và in các lệnh git gợi ý.
4. **Tài liệu.** `CLAUDE.md` thêm một dòng: gia sư chính là DeepTutor, Claude chỉ làm việc khi được gọi. Thêm `.env.example` ở gốc repo.

## Truy cập từ mạng ngoài (Cloudflare Tunnel)
- **Chạy tunnel (lựa chọn của Claude).** Service `cloudflared` (image ghim tag cụ thể) trong `deeptutor/docker-compose.yml`, `tunnel run` với `TUNNEL_TOKEN` từ `deeptutor/.env` (đã gitignore), chỉ chạy khi có `--profile tunnel`. Tunnel trỏ subdomain tới `http://deeptutor:3782`. Không mở thêm port trên máy.
- **Đăng nhập là bắt buộc.** Bật trong `deeptutor/data/user/settings/auth.json` (`enabled: true`); entrypoint của DeepTutor ghi đè biến môi trường từ file này. Người đăng ký đầu tiên thành admin, nên phải đăng ký tại máy trước khi bật tunnel.
- **Lớp bảo vệ thứ hai (khuyên làm).** Cloudflare Access, OTP qua email, chỉ cho email của người học. Người học tự làm trên dashboard theo README.
- **Port 8001: đã kiểm tra, không có vấn đề.** Trong v1.7.5, `web/proxy.ts` chuyển tiếp `/api` sang backend ngay trong container. Chỉ cần port 3782.

## Để lại cho người làm
- Nội dung prompt chi tiết và cách tách phản hồi của Gemini thành hai file.
- Thông báo lỗi khi thiếu key, hoặc khi Gemini trả lỗi hạn mức (429).
