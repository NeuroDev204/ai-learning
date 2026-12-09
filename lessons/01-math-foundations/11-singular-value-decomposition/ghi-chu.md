# Ghi chú: Phase 1, Bài 11

Bài gốc: upstream/phases/01-math-foundations/11-singular-value-decomposition/
Bắt đầu bài: 2026-12-09T07:39:19Z (mốc `since` khi xuất nhật ký chat).

## Trạng thái hiện tại (cập nhật 2026-12-09)
- Đã xong Phần 1–4 trên 6: SVD là gì (xoay–giãn–xoay); dạng tổng các lớp, Eckart–Young, SVD = PCA; SVD tự viết bằng lặp luỹ thừa + bóc lớp; nén ảnh.
- Code đã chạy đúng: `svd_numpy.py`, `svd_scratch.py`, `nen_anh.py`.
- **Việc tiếp theo:** gõ `code/khu_nhieu.py` (Phần 5: khử nhiễu + pseudoinverse). Code đầy đủ có trong nhật ký chat. Kết quả mong đợi:
  - 8 sigma đầu `[44.9 5.49 5.34 5.23 5.12 4.97 4.92 4.82]`; k=1 lỗi 3.6808 (tốt nhất), ảnh nhiễu lỗi 27.0248.
  - Pseudoinverse: nghiệm `[1.5 1.6667]` khớp `pinv` và `lstsq`.
- Còn lại: Phần 6 (hệ gợi ý / LSA, ổn định số học, tổng kết), bài tập (a/b), đóng bài.
- Chưa xuất nhật ký chat cho bài này.

## Lỗi người học gặp
- `s[k + 1]` thiếu `:` (giống lỗi `row[j+1]` ở Bài 2).
- `x, y = np.mgrid[...]` đặt tên ngược; đúng là `y, x` (hàng trước, cột sau).

## Ghi nhớ
- A = U·Σ·Vᵀ; A·vᵢ = σᵢ·uᵢ; dùng được cho mọi ma trận.
- Lỗi khi giữ k lớp = √(tổng σ² bị bỏ).
- Chọn k: nhìn khoảng cách (gap) giữa tín hiệu và sàn nhiễu.
