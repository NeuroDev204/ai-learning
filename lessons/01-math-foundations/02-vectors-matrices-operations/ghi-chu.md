# Ghi chú: Phase 1, Bài 2

## Trạng thái hiện tại (cập nhật 2026-12-06) — ĐỌC KHI HỌC TIẾP
- Đã giảng xong lý thuyết và đưa code 4 bước.
- Người học đang tự gõ `code/matrix_ops.py`: đã gõ xong lớp `Vector` và phần đầu lớp `Matrix` (tới `__repr__`). Chưa gõ từ `__add__` của Matrix trở đi.
- Lỗi gõ cần sửa: trong `Vector.__sub__` viết `other.datas` (thừa chữ s), phải là `other.data`.
- Việc tiếp theo: người học gõ tiếp, mình chạy và so sánh với bản gốc; sau đó giảng phần NumPy (hỏi trước khi cài), bài tập 1-3, câu hỏi ôn; rồi `progress.py done`.
- Quy ước: người học tự gõ code, gia sư không viết hộ phần cần gõ.

## Ghi nhớ
- Shape: (m×n) @ (n×p) = (m×p).
- `*` là nhân từng phần tử, `@` là nhân ma trận.
- Lớp mạng: relu(W @ x + b).
