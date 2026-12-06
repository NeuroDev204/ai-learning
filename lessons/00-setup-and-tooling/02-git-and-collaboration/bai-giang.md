# Bài 2: Git và cộng tác (Git & Collaboration)

Bài gốc: upstream/phases/00-setup-and-tooling/02-git-and-collaboration/ · Loại: Learn · ~30 phút

## Mục tiêu
- Cấu hình danh tính git, dùng quy trình hằng ngày add → commit → push.
- Tạo và gộp branch để thử nghiệm mà không phá nhánh chính.
- Viết `.gitignore` loại file nặng (model checkpoint).
- Đọc lịch sử bằng `git log`.

## Vì sao cần
Bạn sẽ viết hàng trăm file code. Không có version control thì mất việc, không hoàn tác được và không cộng tác được. Git là công cụ; GitHub là nơi lưu mã trên mạng. Repo học này chính là ví dụ: nhờ git mà bạn học tiếp được trên nhiều máy.

## Khái niệm: 4 nơi một thay đổi đi qua
Ví dụ đời thường: gửi bưu kiện.
1. **Working directory** = bàn làm việc, nơi bạn sửa file.
2. **Staging area** = chọn đồ bỏ vào hộp (`git add`).
3. **Local repo** = niêm phong hộp và ghi nhãn, lưu vào kho của máy bạn (`git commit`).
4. **Remote (GitHub)** = gửi hộp lên kho trên mạng (`git push`). Ngược lại: `git fetch` tải về, `git pull` tải và gộp vào bàn làm việc.

Ba điều cần nhớ: commit thường xuyên; push để sao lưu; dùng branch cho thử nghiệm.

## Thuật ngữ
| Thuật ngữ | Nghĩa thật |
|---|---|
| Commit | Ảnh chụp toàn bộ dự án tại một thời điểm, có lời nhắn |
| Branch | Con trỏ trỏ tới một commit, tiến lên khi bạn làm việc (không phải bản sao) |
| Merge | Áp thay đổi của nhánh này vào nhánh khác |
| Remote | Bản sao repo đặt ở nơi khác (GitHub) |
| Fork | Bản sao repo của người khác về tài khoản của bạn, để bạn có quyền ghi |

## Lệnh cần dùng
| Lệnh | Khi nào |
|---|---|
| `git clone` | Lấy repo về |
| `git add` + `git commit` | Lưu công việc |
| `git push` | Sao lưu lên GitHub |
| `git checkout -b` | Thử nghiệm không làm hỏng main |
| `git log --oneline` | Xem lịch sử |

Không cần rebase, cherry-pick trong giáo trình này.

## Thực hành (chạy thật trong thư mục tạm)
- File mới → `git status -s` hiện `??` (untracked).
- `git add a.py` → hiện `A` (staged).
- `git commit` → có commit `b8e73dc Add a.py`.
- `.gitignore` với `*.pt`, `*.pth`, `*.safetensors`: tạo `model.pt`, `w.pth`, `x.safetensors` thì `git status` chỉ còn `.gitignore`, ba file kia bị bỏ qua.
- Branch `experiment/new-optimizer`: sửa và commit ở đó, `main` vẫn giữ `print("hi")`. Sau `git merge`, `main` có thêm `print("v2")`.

## Liên hệ với repo của bạn
Bài gốc dạy fork repo giáo trình. Bạn không cần fork, vì bạn đã có repo riêng `ai-learning` chứa giáo trình dưới dạng submodule `upstream/`. Bạn không sửa `upstream/`.
