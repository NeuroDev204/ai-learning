# Thiết kế: Repo học AI Engineering đồng bộ nhiều máy

Ngày: 2026-12-06 · Trạng thái: đã duyệt

## Mục đích
Người học (chưa có nền tảng AI, mục tiêu đi làm AI engineer, muốn học sâu và kỹ) học toàn bộ giáo trình
`rohitg00/ai-engineering-from-scratch` (542 bài, 20 phase) theo đúng thứ tự, từng bài một, được giảng bằng tiếng Việt.
Mọi thứ (bài giảng, ghi chú, tiến độ, lịch sử chat) nằm trong một repo GitHub để học tiếp trên bất kỳ máy nào mà không gián đoạn.

## Mục tiêu
- Một repo GitHub công khai duy nhất là nguồn sự thật. Clone trên máy mới, chạy một script, học tiếp đúng bài đang dở.
- Giảng chi tiết, dễ hiểu cho người mới, bằng tiếng Việt. Thuật ngữ kỹ thuật giữ nguyên tiếng Anh kèm giải thích.
- Mỗi bài học để lại: bài giảng, ghi chú, câu hỏi ôn, nhật ký chat. Tiến độ ghi trong `PROGRESS.md`.
- Dùng DeepTutor cho hỏi đáp ngoài giờ và quiz ôn tập, với cấu hình đồng nhất giữa các máy.

## Không phải mục tiêu
- Không dịch toàn bộ giáo trình sang tiếng Việt.
- Không commit API key hoặc dữ liệu nội bộ của DeepTutor (trừ phần xuất ra Markdown).
- Không thay đổi nội dung giáo trình gốc.

## Điều làm hỏng dự án dù chạy được
- Lịch sử học chỉ nằm ở một máy.
- Hai máy dùng hai phiên bản giáo trình khác nhau, làm lệch thứ tự bài.
- Lộ API key hoặc thông tin cá nhân lên GitHub. Repo công khai nên nhật ký chat không được chứa key, email hay dữ liệu riêng tư; script xuất nhật ký phải lọc các mẫu này.

## Các cách đã cân nhắc
- A. DeepTutor là gia sư chính: cần API key, dữ liệu nội bộ khó đồng bộ qua git, không điều khiển được buổi học. Loại.
- B. Chỉ Claude Code, không DeepTutor: đơn giản nhưng bỏ yêu cầu dùng DeepTutor. Loại.
- **C. Claude Code giảng chính, DeepTutor bổ trợ (đã chọn):** học đều, đồng bộ sạch bằng Markdown, vẫn dùng DeepTutor.

## Thiết kế
**Cấu trúc repo** (tên tạm: `ai-learning`, GitHub công khai, theo lựa chọn của người học):
```
CLAUDE.md                 quy tắc dạy + cách tiếp tục khi mở máy mới
PROGRESS.md               danh sách bài, đánh dấu đã học, con trỏ "bài hiện tại"
upstream/                 git submodule: ai-engineering-from-scratch, ghim một commit cố định
lessons/<phase>/<bài>/ (tên thư mục lấy nguyên từ giáo trình gốc, ví dụ 00-setup-and-tooling/01-dev-environment/)
  bai-giang.md            bài giảng tiếng Việt
  ghi-chu.md              ghi chú, thuật ngữ, ví dụ
  on-tap.md               câu hỏi ôn và đáp án
  nhat-ky-chat.md         lịch sử chat của buổi học
  code/                   bài tập tự viết khi học
deeptutor/                docker-compose.yml ghim phiên bản, .env.example, README cài đặt
setup.sh                  khởi tạo máy mới: submodule, Python venv, hướng dẫn gắn key
.gitignore                .env, dữ liệu DeepTutor, venv
```

**Luồng một bài:** đọc bài gốc trong `upstream/` → giảng bằng tiếng Việt (mục tiêu, ví dụ đời thường, thuật ngữ, từng bước) → chạy code cùng người học → câu hỏi ôn → ghi 4 file → cập nhật `PROGRESS.md` → commit và push.

**Lịch sử chat:** transcript gốc của Claude Code nằm cục bộ ngoài git, nên mỗi bài mình ghi `nhat-ky-chat.md` vào repo. Cố gắng xuất nguyên văn từ transcript cục bộ bằng script; nếu không ổn thì ghi lại đầy đủ các câu hỏi và trả lời chính.

**Tiếp tục trên máy mới:** clone repo (có submodule), chạy `setup.sh`, mở Claude Code. `CLAUDE.md` chỉ cho mình đọc `PROGRESS.md` và tiếp tục đúng bài.

**DeepTutor:** chạy bằng Docker, image ghim phiên bản. Key LLM nằm trong `.env` cục bộ (không commit). Nạp Knowledge Base theo từng phase để tránh vượt hạn mức.

## Quyết định của mình (người học xem lại)
- Repo GitHub công khai (người học chọn), tên `ai-learning`.
- Giáo trình gốc là submodule ghim commit để mọi máy cùng một phiên bản.
- Tên thư mục dùng slug ASCII để tránh lỗi giữa các hệ điều hành.
- Commit và push sau mỗi bài.

## Việc để người thực hiện quyết
- Cách xuất transcript nguyên văn, chi tiết script.
- Có đưa export của DeepTutor vào git hay không, sau khi xem định dạng thật.
- Thứ tự phase chính xác lấy từ `ROADMAP.md` của giáo trình.
