# Ghi chú: Phase 1, Bài 2

## Trạng thái hiện tại (cập nhật 2026-12-07)
- Bài đã xong: `matrix_ops.py` (Vector, Matrix, relu_matrix, lớp mạng), `numpy_ops.py`, bài tập 1-3 đều chạy đúng.
- Người học bỏ qua câu hỏi ôn (đáp án ghi ở `on-tap.md`).

## Lỗi người học hay gặp (để ý ở bài sau)
- Gõ xong nhưng chưa lưu file (Ctrl+S) hoặc bỏ sót hàm đầu tiên của một khối.
- Ghép nhầm tên hàm với thân hàm khác (`def matmul` mang thân của `__matmul__`, gây đệ quy vô hạn).
- Thiếu dấu `:` khi cắt list: `row[j+1]` thay vì `row[j+1:]`.
- Gõ nhầm số liệu (3.0 thay cho -0.4).
- Ở bài tập, người học chọn xem lời giải thay vì tự viết; nên tiếp tục đưa lựa chọn (a) tự làm / (b) xem lời giải.

## Ghi nhớ
- Shape: (m×n) @ (n×p) = (m×p).
- `*` là nhân từng phần tử, `@` là nhân ma trận.
- Lớp mạng: relu(W @ x + b).
- So số thực: `abs(a - b) < 1e-9`, không dùng `==`.
- det = 0 thì không có nghịch đảo.
