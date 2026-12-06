# Phase 1, Bài 2: Vector, ma trận và các phép toán

Bài gốc: upstream/phases/01-math-foundations/02-vectors-matrices-operations/ (code mẫu: upstream/phases/01-math-foundations/02-vectors-matrices-operations/code/matrices.py) · Loại: Build · ~60 phút

## Mục tiêu
- Tự viết lớp `Matrix`: cộng, nhân từng phần tử, nhân ma trận, chuyển vị, định thức, nghịch đảo.
- Phân biệt nhân từng phần tử (`*`) và nhân ma trận (`@`).
- Làm một lớp mạng nơ-ron: `relu(W @ x + b)`.
- Hiểu broadcasting (cộng bias).

## Lý thuyết
- Ma trận m×n: m hàng, n cột. Lớp 784 vào, 128 ra dùng ma trận 128×784.
- Quy tắc shape: (m×n) @ (n×p) = (m×p); hai số giữa phải bằng nhau. Lỗi "shape mismatch" của PyTorch là do vi phạm quy tắc này.
- Element-wise: nhân vị trí tương ứng, [[1,2],[3,4]] * [[5,6],[7,8]] = [[5,12],[21,32]]. Matrix multiply: tích vô hướng hàng × cột, cùng hai ma trận cho [[19,22],[43,50]].
- Chuyển vị: đổi hàng thành cột (dùng trong backprop). Định thức: hệ số co giãn diện tích; 0 nghĩa là ép bẹp một chiều. Nghịch đảo: hoàn tác phép biến đổi, chỉ có khi định thức khác 0. Ma trận đơn vị: như nhân với 1.
- Broadcasting: cộng bias [10,20,30] vào ma trận 2×3 thì bias được lặp cho từng hàng.
- ReLU: max(0, x).

## Code người học tự gõ: code/matrix_ops.py
Làm theo 4 bước; chi tiết đầy đủ từng dòng có trong bản gốc upstream/phases/01-math-foundations/02-vectors-matrices-operations/docs/en.md (mục Build It).
1. Lớp `Vector`: `__init__`, `__repr__`, `__add__`, `__sub__`, `__mul__`, `dot`, `magnitude`.
2. Lớp `Matrix`: `__init__`, `__repr__`, `__add__`, `__sub__`, `scalar_multiply`, `element_wise_multiply`, `matmul`, `transpose`, `determinant` (đệ quy), `inverse_2x2`, `identity` (staticmethod).
3. Chạy thử với A=[[1,2],[3,4]], B=[[5,6],[7,8]]. Kết quả mong đợi: A+B=[[6,8],[10,12]], A@B=[[19,22],[43,50]], det(A)=-2.
4. Một lớp mạng nơ-ron: weights 2×3 ngẫu nhiên, inputs 3×1, bias 2×1, output = relu(weights @ inputs + bias), shape 2×1.

Chạy: `python3 lessons/01-math-foundations/02-vectors-matrices-operations/code/matrix_ops.py`.

## Phần còn lại của bài (chưa học)
- "Use It": NumPy (`A * B`, `A @ B`, `A.T`, `np.linalg.det`, `np.linalg.inv`, broadcasting). Cần `uv venv` + `uv pip install numpy` (máy chưa có NumPy, hỏi người học trước khi cài).
- Bài tập 1-3 (xác minh nghịch đảo, nghịch đảo 3×3, mạng 2 lớp 3→4→2).
- Câu hỏi ôn.
