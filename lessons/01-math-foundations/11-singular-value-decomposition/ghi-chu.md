# Ghi chú: Phase 1, Bài 11

## Trạng thái hiện tại (cập nhật 2026-12-10)
- Bài đã xong: 4 file code chạy đúng, khớp lần chạy kiểm của gia sư. Bỏ qua bài tập và câu hỏi ôn.
- Học qua 2 ngày (2026-12-09 → 2026-12-10).

## Lỗi người học gặp
- `s[k + 1]` thiếu `:` (giống lỗi `row[j+1]` ở Bài 2).
- `x, y = np.mgrid[...]` đặt tên ngược; đúng là `y, x` (hàng trước, cột sau).
- `khu_nhieu.py` dòng lstsq: `np.round.lstsq`, `rcont`, ngoặc sai, rồi dính 2 lệnh trên một dòng khi dán. Gợi ý: so cấu trúc với dòng liền trên.

## Ghi nhớ
- A = U·Σ·Vᵀ; A·vᵢ = σᵢ·uᵢ; dùng được cho mọi ma trận.
- Lỗi khi giữ k lớp = √(tổng σ² bị bỏ).
- Chọn k: nhìn khoảng cách giữa tín hiệu và sàn nhiễu, đừng đoán.
- Dùng `np.linalg.svd`, không đi qua AᵀA.
