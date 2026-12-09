# Ghi chú: Phase 1, Bài 10

## Trạng thái hiện tại (cập nhật 2026-12-09)
- Bài đã xong: 4 file code chạy đúng, khớp lần chạy kiểm của gia sư. Bỏ qua bài tập và câu hỏi ôn.
- Bài tiếp theo: 01-math-foundations/11-singular-value-decomposition.

## Lỗi người học gặp
- Lưu `pca.py` nhầm vào thư mục Bài 9; gia sư `git mv` sang Bài 10.
- `pca_classifier.py`: gõ `y = mnist.data` thay vì `mnist.target` (chép nhầm dòng liền kề, lỗi lặp lại từ các bài trước).

## Ghi nhớ
- PCA = vector riêng của ma trận hiệp phương sai.
- Chọn k: tổng explained variance ~95% hoặc điểm khuỷu tay.
- Nhiều chiều hơn không luôn tốt hơn (k=50 > k=200 trên MNIST nhỏ).
- fit trên tập train, chỉ transform tập test (tránh data leakage).
