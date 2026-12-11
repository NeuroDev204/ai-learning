# DeepTutor + Gemini — gia sư chính

Từ 2026-12-10, việc học hằng ngày diễn ra trong DeepTutor, chạy bằng API key Gemini, để tiết kiệm chi phí Claude. Ghi chú và tiến độ vẫn lưu trong repo như trước, do `scripts/ghi_chu_gemini.py` tạo. Claude Code chỉ làm việc khi được gọi.

## 1. Chạy tại máy

```bash
cd deeptutor
docker compose up -d
```

Mở http://127.0.0.1:3782 → **Settings → Providers**, thêm API key Gemini và chọn model chat.

## 1b. Model và Knowledge Base (đã cài)

- Chat dùng \`gemini-3.5-flash-lite\` (\`gemini-3.5-flash\` hết hạn mức ngày rất nhanh ở gói miễn phí vì mỗi lượt chat gọi model nhiều lần). Hình tương tác tự gắn dưới bài giảng nhờ bản vá trong \`patches/\` (xem \`patches/README.md\`); \`gemini-2.5-flash\` trả lỗi 404 với tài khoản mới. Embedding dùng \`gemini-embedding-001\` với \`batch_size=1\` (bản \`gemini-embedding-2\` chỉ cho 1000 request/ngày ở gói miễn phí; bản 001 qua adapter OpenAI-compatible báo lỗi "indices" nếu gửi theo lô). Kiểm tra bằng: \`docker compose exec deeptutor python -m deeptutor_cli doctor --online\`.
- Repo được mount **chỉ đọc** vào \`/app/curriculum\`, gồm \`upstream\`, \`lessons\` và \`PROGRESS.md\`.
- Knowledge Base \`ai-learning\` (mặc định) gồm bài gốc phase 01, \`bai-giang\`/\`ghi-chu\`/\`on-tap\` của các bài đã học, và \`PROGRESS.md\`. Sang phase mới hoặc học thêm bài, nạp thêm bằng \`python -m deeptutor_cli kb add ai-learning ...\` (chạy trong container).
- Bắt đầu chat: chọn KB \`ai-learning\`, rồi gõ "Đọc PROGRESS.md và ghi chú bài trước, dạy tiếp bài hiện tại bằng tiếng Việt".

## 2. Bật đăng nhập (bắt buộc trước khi mở ra Internet)

Đăng nhập **không** bật được bằng biến môi trường. Entrypoint của DeepTutor đọc `data/user/settings/auth.json` và ghi đè lên biến môi trường. Hãy sửa file đó:

```json
"enabled": true,
"cookie_secure": true
```

Rồi chạy `docker compose up -d --force-recreate`.

Ngay sau đó, mở http://127.0.0.1:3782 **trên chính máy này** và đăng ký tài khoản. **Người đăng ký đầu tiên trở thành admin**, sau đó đăng ký bị đóng. Phải đăng ký xong **trước khi** bật tunnel, nếu không người lạ có thể vào đăng ký trước bạn.

Kiểm tra:
```bash
curl -s 127.0.0.1:3782/api/auth/status          # "enabled":true
curl -s 127.0.0.1:3782/api/auth/is_first_user   # false = đã có admin
```

## 3. Truy cập từ mạng ngoài (Cloudflare Tunnel)

Đang chạy tại https://tutor.neuro.io.vn. Router không cần mở port nào: \`cloudflared\` tự kết nối ra Cloudflare.

- DNS của \`neuro.io.vn\` nằm ở **Cloudflare** (nameserver \`coen\`/\`liv.ns.cloudflare.com\`, đặt ở Vietnix). Các site Vercel dùng bản ghi **DNS only** (mây xám): \`A @ 76.76.21.21\`, \`CNAME www\` và \`CNAME morphix\` trỏ tới \`cname.vercel-dns.com\`.
- \`tutor\` là bản ghi CNAME trỏ tới \`<tunnel-id>.cfargotunnel.com\` (proxied).
- Tunnel \`deeptutor\` tạo ở Zero Trust → Networks → Tunnels. Token của nó nằm ở \`TUNNEL_TOKEN\` trong \`deeptutor/.env\`. \`cloudflared\` chạy với \`--url http://deeptutor:3782\`, nên không cần khai báo Public Hostname trên dashboard.
- Bật: \`docker compose --profile tunnel up -d\`. Kiểm tra: \`docker compose logs cloudflared --tail 20\` (phải thấy dòng "Registered tunnel connection").

**Khuyên làm thêm: Cloudflare Access.** Vào Zero Trust → **Access → Applications → Add → Self-hosted**, domain \`tutor.neuro.io.vn\`. Tạo policy Allow, Include → Emails → email của bạn, đăng nhập bằng One-time PIN.

⚠️ Không bao giờ đặt \`"enabled": false\` trong \`auth.json\` khi tunnel đang chạy.

## 4. Cuối mỗi bài: ghi chú + tiến độ

1. Trong DeepTutor, mở phiên chat của bài và chọn **Export → Markdown** để tải file `.md` về.
2. Ở gốc repo, lần đầu tiên: `cp .env.example .env` rồi điền `GEMINI_API_KEY`. Key lấy ở Google AI Studio.
3. Chạy:
   ```bash
   python3 scripts/ghi_chu_gemini.py 01-math-foundations/09-information-theory ~/Downloads/chat.md
   ```
   Script che key và email, rồi tạo `ghi-chu.md`, `on-tap.md`, `nhat-ky-chat.md` trong `lessons/<id>/` và đánh dấu `[x]` trong `PROGRESS.md`. Script không ghi đè bài đã có ghi chú.
4. `git add lessons/<id> PROGRESS.md` → `git diff --cached` (xem kỹ: không có key, email) → `git commit` → `git push`.

## Quy tắc
- Key và dữ liệu nằm trong `deeptutor/data/` và `.env`, cả hai **đã gitignore**. Mỗi máy tự nhập key riêng.
- Nạp Knowledge Base từ `upstream/phases/<phase>/` theo **từng phase** để không vượt hạn mức free tier.
- Phiên bản đã ghim: DeepTutor `1.7.5`, cloudflared `2026.12.0`. Muốn nâng cấp thì đổi tag có chủ ý.
- Mặc định **không commit gì** trong `data/`.

## 5. Tự động: dạy đúng bài và "xong bài"

- `scripts/deeptutor_sync.py` chạy mỗi phút qua systemd user timer `ai-learning-sync.timer` (`~/.config/systemd/user/`, linger bật nên chạy cả khi chưa đăng nhập).
- Nó ghi Learning journal (`data/learning_journal/journal.json`): bài hiện tại + quy tắc dạy. DeepTutor chèn journal vào mọi cuộc chat, nên mở "New conversation" là gia sư biết dạy bài nào.
- Người học gõ đúng `xong bài` trong một cuộc chat: script xuất cuộc chat đó, gọi `ghi_chu_gemini.py` (ghi-chu, on-tap, nhat-ky-chat, đánh dấu xong), tạo thư mục bài tiếp, commit + push `lessons/` và `PROGRESS.md` (từ chối nếu diff có key/email), nạp bài gốc mới + ghi chú vào KB, cập nhật journal.
- Trạng thái ở `data/sync_state.json`; lỗi push/KB được thử lại ở lần chạy sau mà không ghi chú lại.
- Xem log: `journalctl --user -u ai-learning-sync -n 20`. Tắt: `systemctl --user disable --now ai-learning-sync.timer`.
