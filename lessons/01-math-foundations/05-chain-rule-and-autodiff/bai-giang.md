# Phase 1, Bài 5: Quy tắc chuỗi và tự động tính đạo hàm (Chain Rule & Autodiff)

Bài gốc: upstream/phases/01-math-foundations/05-chain-rule-and-autodiff/ · Loại: Build · ~90 phút

## Mục tiêu
- Tự viết bộ autodiff nhỏ (lớp `Value`) theo chế độ ngược (reverse mode).
- Lượt xuôi / lượt ngược trên đồ thị tính toán, sắp xếp tô-pô.
- Huấn luyện MLP giải XOR chỉ bằng code tự viết (micrograd).
- Kiểm tra gradient bằng đạo hàm số (gradient checking).

## Lý thuyết
- Quy tắc chuỗi: y = f(g(x)) → dy/dx = dy/dg · dg/dx (bánh răng nối nhau: tỉ số nhân lại). Ví dụ sin(x²) → cos(x²)·2x.
- Đồ thị tính toán: mỗi phép là một nút. Lượt xuôi tính giá trị; lượt ngược bắt đầu dy/dy = 1, mỗi nút nhân gradient phía sau với đạo hàm cục bộ.
- Quy tắc cục bộ: `+` chuyển nguyên gradient cho cả hai đầu vào; `*` chuyển gradient × giá trị đầu vào kia; relu chuyển 1 nếu dương, 0 nếu không.
- Ví dụ y = relu(x1·x2 + b), x1=2, x2=3, b=1: dy/dx1 = 3, dy/dx2 = 2, dy/db = 1.
- Chế độ xuôi: một lượt / một đầu vào. Chế độ ngược: một lượt cho mọi đầu vào → hợp với mạng nơ-ron (triệu trọng số, 1 loss) = backpropagation.
- `_backward` là closure, cất lại để gọi ở lượt ngược; dùng `+=` vì một nút có thể được dùng nhiều chỗ.
- Sắp xếp tô-pô (như thứ tự mặc quần áo): `backward()` đi danh sách tô-pô ngược lại.
- Trừ và chia dựng từ `+`, `*`, `**` nên được gradient miễn phí. Đạo hàm: x^n → n·x^(n−1); exp → exp; log → 1/x; tanh → 1 − tanh².
- Vòng huấn luyện: lượt xuôi + loss → xoá grad → `loss.backward()` → `p.data -= lr * p.grad`.
- XOR không tách được bằng một đường thẳng nên cần lớp ẩn.
- Gradient checking: so autodiff với (f(x+h) − f(x−h)) / 2h; dùng khi thêm phép mới hoặc khi mạng không học; không dùng khi huấn luyện thật (chậm).

## Code
- `code/autograd.py`: lớp `Value` (+, *, relu, neg, sub, radd, rmul, rsub, pow, truediv, exp, log, tanh, backward).
- `code/mlp_xor.py`: Neuron, Layer, MLP([2, 4, 1]) 17 tham số; seed 42, loss 4.1491 → 0.2936, cả 4 dự đoán đúng dấu.
- `code/gradient_check.py`: tanh(x³ + 2x + 1) tại 0.5: autodiff = số = 0.15252426, chênh 3.66e-10.

## Bài tập
- Người học bỏ qua. Bài 1-2 đã có sẵn đáp án kiểm tra (d/dx x³ tại 2 = 12; tanh'(0) = 1, tanh'(2) ≈ 0.0707). Bài 3 (một nơ-ron, so với PyTorch) và Bài 4 (số đối ngẫu, forward mode) chưa làm. Máy chưa cài PyTorch.
