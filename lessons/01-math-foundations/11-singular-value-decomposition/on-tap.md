# Ôn tập: 01-math-foundations/11-singular-value-decomposition

Bài gốc: upstream/phases/01-math-foundations/11-singular-value-decomposition/

## Câu hỏi và đáp án (người học bỏ qua phần hỏi; đáp án do gia sư ghi)
1. **SVD hơn phân rã riêng ở đâu?** Dùng được cho mọi ma trận, kể cả chữ nhật; σ luôn thực và ≥ 0.
2. **U, Σ, V nghĩa là gì?** Vᵀ xoay không gian đầu vào, Σ kéo giãn theo trục, U xoay sang không gian đầu ra.
3. **Giữ k lớp thì lỗi bao nhiêu?** √(tổng bình phương các σ bị bỏ); đó là xấp xỉ hạng k tốt nhất (Eckart–Young).
4. **Vì sao nhiễu không nén được?** Nhiễu không có cấu trúc chung, các σ gần bằng nhau, bỏ lớp nào cũng mất nhiều.
5. **Pseudoinverse dùng để làm gì?** Giải hệ nhiều phương trình hơn ẩn theo bình phương tối thiểu: x = A⁺b.
6. **SVD liên quan PCA thế nào?** Với dữ liệu đã căn giữa, V là các hướng chính, σ²/(n−1) là phương sai theo mỗi hướng.
