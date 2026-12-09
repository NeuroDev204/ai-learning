import numpy as np

A = np.array([[3.0, 1.0, 2.0, 0.0],
              [1.0, 3.0, 0.0, 2.0],
              [2.0, 0.0, 3.0, 1.0],
              [4.0, 4.0, 2.0, 2.0],
              [0.0, 2.0, 1.0, 3.0]])

U, s, Vt = np.linalg.svd(A, full_matrices=False)
print("Cac gia tri suy bien:", np.round(s, 4))
print("U @ diag(s) @ Vt == A ?", np.allclose(U @ np.diag(s) @ Vt, A))
A_k = np.zeros_like(A)
for k in range(len(s)):
    A_k += s[k] * np.outer(U[:, k], Vt[k])
    err = np.linalg.norm(A - A_k)
    du_doan = np.sqrt(np.sum(s[k + 1:] ** 2))
    print(f"Giu {k + 1} lop: loi = {err:.4f}, du doan tu sigma = {du_doan:.4f}")

# ket noi voi pca (bai 10)
np.random.seed(0)
X = np.random.normal(0, 1, (200, 3)) @ np.array([[2.0, 0, 0], [1, 1, 0], [0, 0, 0.3]])
Xc = X - X.mean(axis=0)
_, s2, _ = np.linalg.svd(Xc, full_matrices=False)
eigvals = np.sort(np.linalg.eigvalsh(np.cov(Xc, rowvar=False)))[::-1]
print("Tri rieng cua ma tran hiep phuong sai:", np.round(eigvals, 4))
print("sigma^2 / (n-1): ", np.round(s2 ** 2 / (len(X) - 1), 4))
