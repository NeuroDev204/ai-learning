# DeepTutor (tùy chọn)

DeepTutor là ứng dụng tự host, dùng cho hỏi đáp ngoài giờ và quiz ôn tập. Phần giảng chính vẫn do Claude Code đảm nhiệm.

## Chạy

```bash
cd deeptutor
docker compose up -d
```

Mở http://127.0.0.1:3782 → **Settings → Providers**, thêm API key (Gemini free tier hoặc Claude) và chọn model chat.

## Quy tắc
- Key và dữ liệu nằm trong `deeptutor/data/`, **đã gitignore**. Mỗi máy tự nhập key riêng.
- Nạp Knowledge Base từ `upstream/phases/<phase>/` theo **từng phase** để không vượt hạn mức free tier.
- Phiên bản ghim ở `docker-compose.yml` (1.7.5). Muốn nâng cấp thì đổi tag có chủ ý.
- Chưa kiểm tra dữ liệu DeepTutor có an toàn để commit hay không. Mặc định **không commit gì** trong `data/`.
