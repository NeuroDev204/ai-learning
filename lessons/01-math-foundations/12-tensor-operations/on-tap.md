# Ôn tập: 01-math-foundations/12-tensor-operations

1. Khi thay đổi shape của tensor bằng hàm `.reshape()`, dữ liệu trong bộ nhớ RAM có bị sao chép không?
*Đáp án:* Không. `.reshape()` chỉ thay đổi metadata (shape và strides) chứ không tốn bộ nhớ sao chép dữ liệu thật trong RAM (trừ trường hợp tensor non-contiguous).

2. Trong cơ chế Broadcasting, điều kiện để hai chiều (dimensions) được coi là tương thích là gì?
*Đáp án:* Xét từ phải sang trái, hai chiều được coi là tương thích nếu chúng bằng nhau hoặc một trong hai chiều có kích thước bằng 1.

3. Cú pháp `np.einsum('ik,kj->ij', A, B)` thực hiện phép toán nào giữa hai ma trận $A$ và $B$?
*Đáp án:* Thực hiện phép nhân ma trận (matrix multiplication), tương đương với `A @ B`.

4. Để tính tích ngoài (outer product) của hai vector $u$ shape `(n,)` và $v$ shape `(m,)` tạo ra ma trận shape `(n, m)` bằng `einsum`, ta viết chuỗi ký hiệu như thế nào?
*Đáp án:* `np.einsum('i,j->ij', u, v)`.

5. Phép toán `Squeeze` và `Unsqueeze` khác nhau như thế nào?
*Đáp án:* `Squeeze` loại bỏ các trục có kích thước bằng 1 (`size == 1`), còn `Unsqueeze` (hoặc `expand_dims`) thêm một trục mới có kích thước bằng 1 tại vị trí chỉ định.
