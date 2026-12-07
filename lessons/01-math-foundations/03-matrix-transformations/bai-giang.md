# Phase 1, Bài 3: Phép biến đổi ma trận (Matrix Transformations)

Bài gốc: upstream/phases/01-math-foundations/03-matrix-transformations/ · Loại: Build · ~75 phút

## Mục tiêu
- Tạo ma trận xoay, co giãn, nghiêng, lật và áp lên điểm 2D.
- Ghép biến đổi bằng nhân ma trận; thứ tự quan trọng.
- Tìm trị riêng / vector riêng của ma trận 2×2.
- Hiểu vai trò của eigenvalue trong PCA và độ ổn định RNN.

## Lý thuyết
- Ma trận 2×2 = cách kéo "tấm cao su". Cột 1 = nơi e1=[1,0] đi tới, cột 2 = nơi e2=[0,1] đi tới.
- Xoay θ: [[cos θ, -sin θ], [sin θ, cos θ]]; (cos θ, sin θ) = vị trí trên vòng tròn bán kính 1. Python dùng radian: 180° = π.
- Co giãn: [[sx, 0], [0, sy]]. Nghiêng: [[1, kx], [ky, 1]] (chồng sách bị đẩy). Lật qua trục y: [[-1, 0], [0, 1]]; qua trục x: [[1, 0], [0, -1]].
- det: xoay 1, co giãn sx·sy, nghiêng 1, lật -1, suy biến 0.
- Ghép: làm A rồi B = B @ A (đọc phải sang trái). S @ R ≠ R @ S (không giao hoán). Mạng nhiều lớp = ghép nhiều biến đổi.
- Eigen: A @ v = λ·v. v là hướng không bị lệch, λ là hệ số kéo. Ví dụ [[2,1],[1,2]]: [1,1] có λ=3, [1,-1] có λ=1.
- Phương trình đặc trưng 2×2: λ² − trace·λ + det = 0. Tổng các λ = trace, tích = det. Δ < 0 → λ phức (phép xoay không có hướng riêng thực).
- Vector riêng chỉ xác định tới một hệ số: v và -v cùng đúng (NumPy có thể trả dấu ngược).
- Eigendecomposition: A = V @ D @ V⁻¹ (đổi sang trục riêng, co giãn, đổi về).
- AI: PCA = vector riêng của ma trận hiệp phương sai; RNN: |λ| > 1 bùng nổ gradient, |λ| < 1 biến mất gradient.

## Code
- `code/transformations.py`: rotation_2d, scaling_2d, shearing_2d, reflection_x/y, mat_vec_mul, mat_mul, ghép biến đổi, eigenvalues_2x2, eigenvector_2x2, det_2x2.
- `code/numpy_transforms.py`: np.linalg.eig, np.diag, kiểm tra V @ D @ V⁻¹ = B.

## Bài tập
1. `code/bai_tap_1.py`: biến đổi hình vuông đơn vị; xoay giữ nguyên 4 cạnh (1) và 2 đường chéo (√2).
2. `code/bai_tap_2.py`: [[4,2],[1,3]] có trace 7, det 10, λ² − 7λ + 10 = 0 → λ = 5, 2; khớp NumPy.
3. `code/bai_tap_3.py`: M = H @ S @ R (xoay 30°, co giãn 1.5/0.8, nghiêng 0.3) biến đường tròn thành elip nghiêng; det(M) = 1.2 = tích các det.
