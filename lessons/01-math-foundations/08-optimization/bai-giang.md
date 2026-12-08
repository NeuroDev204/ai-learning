# Phase 1, Bài 8: Tối ưu hoá (Optimization)

Bài gốc: upstream/phases/01-math-foundations/08-optimization/ · Code: code/optimizers.py

Ý chính: huấn luyện = tìm đáy thung lũng loss. Mỗi optimizer là một cách xuống đáy nhanh và chắc hơn.

- **Gradient descent**: w = w − lr × gradient.
- **Learning rate**: quá lớn thì vọt qua/phân kỳ, quá nhỏ thì chậm. Khởi điểm: 0.001 cho Adam, 0.01 cho SGD+momentum.
- **Batch / SGD / mini-batch**: toàn bộ dữ liệu / 1 mẫu / 32-256 mẫu mỗi bước. Mini-batch là cách dùng thực tế; nhiễu giúp thoát hố nông và điểm yên ngựa.
- **Momentum**: v = β·v + g; w = w − lr·v. Triệt tiêu zigzag, cộng dồn hướng xuống dốc. β = 0.9.
- **Adam**: m = trung bình động của g, v = trung bình động của g²; bias correction m̂ = m/(1−β₁ᵗ), v̂ = v/(1−β₂ᵗ); w = w − lr·m̂/(√v̂ + ε). Chia cho √v̂ cho mỗi trọng số một learning rate riêng. Mặc định lr=0.001, β₁=0.9, β₂=0.999, ε=1e-8.
- **Lịch learning rate**: step decay, exponential decay, cosine annealing, warmup.
- **Lồi / không lồi**: hàm lồi có một đáy; loss mạng nơ-ron không lồi. Trở ngại chính là điểm yên ngựa. Đáy phẳng tổng quát tốt hơn đáy nhọn.
- **Thực hành**: bắt đầu Adam 0.001; SGD+momentum khi cần độ chính xác cuối tốt nhất; AdamW cho transformer; không ổn định thì giảm lr.

## Kết quả Rosenbrock (đáy (1,1)), 5000 bước từ (−1, 1)
GD lr 0.0005: (0.798, 0.636), loss 0.0408 · SGD+M lr 0.0001: (0.940, 0.884), loss 0.00356 · Adam lr 0.01: (0.999992, 0.999984), loss ≈ 0.
