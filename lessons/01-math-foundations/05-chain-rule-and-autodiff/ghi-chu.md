# Ghi chú: Phase 1, Bài 5

## Trạng thái hiện tại (cập nhật 2026-12-08)
- Bài đã xong: autograd.py, mlp_xor.py, gradient_check.py chạy đúng (khớp từng chữ số với lần chạy kiểm của gia sư).
- Người học bỏ qua câu hỏi kiểm tra và bỏ qua bài tập của bài này.
- Bài 4 (Giải tích) đã được học trên máy khác; phiên này pull về.
- Máy chưa có PyTorch; hỏi trước khi cài (nặng).

## Lỗi trong bài
- Gia sư ghi sai giá trị mong đợi (-0.6501) trong ví dụ kiểm tra; đúng là -0.79 (đã kiểm bằng đạo hàm số). Bài học: luôn chạy thử trước khi đưa số mong đợi.

## Ghi nhớ
- dy/dx = dy/dg · dg/dx.
- `+` chuyển nguyên gradient; `*` chuyển gradient × đầu vào kia.
- Xoá grad trước mỗi `backward()` vì gradient cộng dồn.
- Khuôn huấn luyện: forward → zero grad → backward → update.
