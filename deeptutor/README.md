# DeepTutor + Gemini — gia sư chính

Từ 2026-12-10, việc học hằng ngày diễn ra trong DeepTutor, chạy bằng API key Gemini, để tiết kiệm chi phí Claude. Ghi chú và tiến độ vẫn lưu trong repo như trước, do `scripts/ghi_chu_gemini.py` tạo. Claude Code chỉ làm việc khi được gọi.

## 1. Chạy tại máy

```bash
cd deeptutor
docker compose up -d
```

Mở http://127.0.0.1:3782 → **Settings → Providers**, thêm API key Gemini và chọn model chat.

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

1. Cloudflare dashboard → **Zero Trust → Networks → Tunnels → Create tunnel** (loại Cloudflared). Chọn Docker và copy token.
2. Trong tunnel, vào **Public Hostname**: đặt `<subdomain>.<tên-miền>`, Service là `HTTP`, URL là `deeptutor:3782`.
3. Tạo `deeptutor/.env` (đã gitignore) từ `.env.example` rồi điền `TUNNEL_TOKEN=...`.
4. Chạy `docker compose --profile tunnel up -d`.

**Khuyên làm thêm: Cloudflare Access.** Vào Zero Trust → **Access → Applications → Add → Self-hosted**, domain là subdomain ở trên. Tạo policy Allow, Include → Emails → email của bạn. Đăng nhập bằng One-time PIN. Khi đó người lạ không thấy được cả trang đăng nhập.

⚠️ Không bao giờ đặt `"enabled": false` trong `auth.json` khi tunnel đang chạy. Nếu làm vậy, ai biết subdomain cũng dùng được key Gemini của bạn.

## 3b. Hoặc: host công khai ngay trên máy này (Caddy + DuckDNS)

Dùng khi DNS của tên miền không nằm ở Cloudflare (ví dụ ở Vietnix). Cần IP công khai thật, không bị CGNAT.

1. **IP tĩnh trong mạng nhà** cho máy này (ví dụ `192.168.2.7`): `nmcli con mod "<tên Wi-Fi>" ipv4.method manual ipv4.addresses 192.168.2.7/24 ipv4.gateway 192.168.2.1`, hoặc đặt DHCP reservation trên router (an toàn hơn vì router sẽ không cấp trùng địa chỉ này cho máy khác).
2. **Router:** chuyển tiếp (port forward) **TCP 80 và 443** tới `192.168.2.7`.
3. **DuckDNS:** đăng nhập https://www.duckdns.org, tạo một tên (ví dụ `<tên>.duckdns.org`) và copy token.
4. **DNS ở nhà cung cấp tên miền:** thêm bản ghi `CNAME` tên `tutor` trỏ tới `<tên>.duckdns.org`. Bạn chỉ cần tạo bản ghi này một lần; khi IP nhà đổi, DuckDNS tự cập nhật.
5. **`deeptutor/.env`:** điền `DEEPTUTOR_DOMAIN`, `BASIC_AUTH_USER`, `BASIC_AUTH_HASH` (đặt trong **nháy đơn**), `DUCKDNS_SUBDOMAIN`, `DUCKDNS_TOKEN`. Tạo hash bằng:
   ```bash
   docker run --rm -it caddy:2.11.9 caddy hash-password
   ```
6. Chạy `docker compose --profile public up -d`. Caddy tự xin chứng chỉ HTTPS từ Let's Encrypt. Xem log bằng `docker compose logs caddy --tail 30`.

**Tự khởi động:** Docker đã được bật cùng hệ thống, và mọi service dùng `restart: unless-stopped`, nên DeepTutor, Caddy và DuckDNS tự chạy lại khi máy khởi động. Riêng lệnh `docker compose down` sẽ tắt hẳn các container; muốn chúng tự chạy lại thì chạy lại lệnh `up` ở bước 6.

Khi vào trang, trình duyệt hỏi mật khẩu của Caddy trước, rồi mới tới trang đăng nhập DeepTutor.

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
