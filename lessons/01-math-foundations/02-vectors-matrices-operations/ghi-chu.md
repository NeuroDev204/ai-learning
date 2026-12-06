# Ghi chú: Phase 1, Bài 2

## Trạng thái hiện tại (cập nhật 2026-12-06) — ĐỌC KHI HỌC TIẾP
- Đã giảng xong lý thuyết và đưa code 4 bước.
- Người học đang tự gõ `code/matrix_ops.py`: `Vector` đầy đủ và đúng; `Matrix` mới tới `__init__` và `__repr__` (26 dòng, 2026-12-06 23:35). Còn thiếu: `__add__`, `__sub__`, `scalar_multiply`, `element_wise_multiply`, `matmul`, `transpose`, `determinant`, `inverse_2x2`, `identity`, và Bước 4 (`relu_matrix`, lớp mạng). Người học nói đã gõ thêm nhưng chưa lưu/push khi kiểm tra; nếu file trên máy mới vẫn ngắn thì gõ tiếp.
- Lỗi `other.datas` trong `Vector.__sub__` đã được người học sửa (kiểm tra lúc 23:36).
- Việc tiếp theo: người học gõ tiếp, mình chạy và so sánh với bản gốc; sau đó giảng phần NumPy (hỏi trước khi cài), bài tập 1-3, câu hỏi ôn; rồi `progress.py done`.
- Quy ước: người học tự gõ code, gia sư không viết hộ phần cần gõ.

## Ghi nhớ
- Shape: (m×n) @ (n×p) = (m×p).
- `*` là nhân từng phần tử, `@` là nhân ma trận.
- Lớp mạng: relu(W @ x + b).
