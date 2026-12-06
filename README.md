# ai-learning

Repo học **AI Engineering from Scratch** bằng tiếng Việt, từng bài một, đồng bộ trên nhiều máy.

Giáo trình gốc: [rohitg00/ai-engineering-from-scratch](https://github.com/rohitg00/ai-engineering-from-scratch) (submodule `upstream/`, ghim một commit cố định).

## Học tiếp trên máy mới

```bash
git clone --recurse-submodules <url-repo> ai-learning
cd ai-learning
./setup.sh
```

Sau đó mở Claude Code trong thư mục này. Gia sư đọc `PROGRESS.md` và học tiếp đúng bài đang dở.

## Cấu trúc

- `PROGRESS.md` — tiến độ từng bài
- `lessons/<phase>/<bài>/` — bài giảng, ghi chú, ôn tập, nhật ký chat, code
- `CLAUDE.md` — quy tắc dạy
- `deeptutor/` — cấu hình DeepTutor (tùy chọn)
- `scripts/` — công cụ tạo tiến độ, tạo thư mục bài, xuất nhật ký chat
