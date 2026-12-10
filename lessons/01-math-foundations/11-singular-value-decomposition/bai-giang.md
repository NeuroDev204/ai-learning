# Phase 1, Bài 11: Phân rã giá trị suy biến (SVD)

Bài gốc: upstream/phases/01-math-foundations/11-singular-value-decomposition/ · Loại: Build · ~120 phút

## Mục tiêu
- Tự viết SVD bằng lặp luỹ thừa; hiểu ý nghĩa hình học của U, Σ, Vᵀ.
- Nén ảnh bằng SVD cắt ngắn; đo tỉ lệ nén và lỗi.
- Pseudoinverse để giải bài toán bình phương tối thiểu.
- Nối SVD với PCA, hệ gợi ý, LSA.

## Lý thuyết
- Mọi ma trận m×n: A = U·Σ·Vᵀ = xoay · giãn · xoay (ví dụ nặn quả cầu đất sét thành quả trứng). A·vᵢ = σᵢ·uᵢ; σ ≥ 0, xếp giảm dần; hạng = số σ khác 0.
- Dạng tổng các lớp: A = Σ σᵢ·uᵢ·vᵢᵀ (mỗi lớp hạng 1). Eckart–Young: giữ k lớp đầu là xấp xỉ hạng k tốt nhất; lỗi Frobenius = √(σₖ₊₁² + … + σᵣ²).
- σ² là trị riêng của AᵀA; V là vector riêng của AᵀA. SVD trên dữ liệu đã căn giữa = PCA (σ²/(n−1) = trị riêng hiệp phương sai).
- Lặp luỹ thừa: nhân lặp với M rồi chuẩn hoá → hướng có trị riêng lớn nhất. Bóc lớp (deflation): A ← A − σ·u·vᵀ.
- Nén ảnh: lưu k·(m+n+1) số thay vì m·n. Chỉ tốt khi dữ liệu có cấu trúc (σ giảm nhanh); nhiễu không nén được.
- Khử nhiễu: tín hiệu ở vài σ lớn, nhiễu là "sàn" σ nhỏ đều nhau; cắt tại khoảng cách (gap).
- Pseudoinverse: A⁺ = V·Σ⁺·Uᵀ (σ → 1/σ, giữ 0 là 0); x = A⁺b là nghiệm bình phương tối thiểu.
- Hệ gợi ý: U = gu người dùng, Vᵀ = hồ sơ phim theo yếu tố ẩn. LSA: SVD bảng từ × văn bản, tiền thân của word embeddings.
- Ổn định số: đi qua AᵀA bình phương số điều kiện (10⁶ → 10¹²); dùng `np.linalg.svd`.

## Code
- `code/svd_numpy.py`: σ = [8.6125, 4, 2.4133, 0] (hàng 4 = hàng 1 + hàng 2 nên hạng 3); lỗi đo = lỗi dự đoán từ σ; σ²/(n−1) = trị riêng hiệp phương sai.
- `code/svd_scratch.py`: power_iteration, svd_from_scratch; σ khớp NumPy [3.4038 2.2974 1.0119 0.4588], lỗi tái tạo 0.
- `code/nen_anh.py`: ảnh có cấu trúc k=10 lỗi 5% với 8.3% dung lượng; nhiễu k=50 vẫn lỗi 67%.
- `code/khu_nhieu.py`: σ₁ = 44.9, sàn nhiễu ~5; k=1 lỗi 3.68 so với 27.02 (giảm 86%), k lớn hơn tệ hơn; pseudoinverse cho y = 1.5x + 1.667, khớp pinv và lstsq.

## Bài tập
- Người học bỏ qua (SVD qua AᵀA; nén ảnh thật; hệ gợi ý 10×8 hạng 3; LSA 3 chủ đề; tìm k tốt nhất theo mức nhiễu).
