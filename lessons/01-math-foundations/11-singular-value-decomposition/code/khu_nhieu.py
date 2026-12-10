import numpy as np

np.random.seed(42)
clean = np.outer(np.sin(np.linspace(0, 4 * np.pi, 100)),
                 np.cos(np.linspace(0, 2 * np.pi, 80)))
noise = 0.3 * np.random.randn(100, 80)
noisy = clean + noise

U, S, Vt = np.linalg.svd(noisy, full_matrices=False)
print("8 sigma dau:", np.round(S[:8], 2))

for k in [1, 2, 5, 20]:
    denoised = U[:, :k] @ np.diag(S[:k]) @ Vt[:k, :]
    print(f"k={k:>2d}: loi so voi anh sach = {np.linalg.norm(denoised - clean):.4f}")
print(f"Anh nhieu: loi so voi anh sach ={np.linalg.norm(noisy - clean):.4f}")

# pseudoinverse

A = np.array([[1, 1], [2, 1], [3, 1]], dtype=float)
b = np.array([3, 5, 6], dtype=float)

U, S, Vt = np.linalg.svd(A, full_matrices=False)
A_pinv = Vt.T @ np.diag(1.0 / S) @ U.T

x_svd = A_pinv @ b
print("\nNghiem bang SVD: ", np.round(x_svd, 4))
print("np.linalg.pinv: ", np.round(np.linalg.pinv(A) @ b, 4))
print("np.linalg.lstsq:     ", np.round(np.linalg.lstsq(A, b, rcond=None)[0], 4))
print("A @ x= ", np.round(A @ x_svd, 4), "so voi b =", b)
