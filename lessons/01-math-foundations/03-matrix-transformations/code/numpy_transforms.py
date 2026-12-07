import numpy as np
theta = np.pi / 4
R = np.array([[np.cos(theta), -np.sin(theta)],
              [np.sin(theta), np.cos(theta)]])
point = np.array([1.0, 0.0])
print(f"Rotate (1,0) by by 45 deg: {R @ point}")

A = np.array([[2, 1], [1, 2]], dtype=float)
eigenvalues, eigenvectors = np.linalg.eig(A)
print(f"Eigenvalues: {eigenvalues}")
print(f"Eigenvectors (columns):\n {eigenvectors}")

B = np.array([[3, 1], [0, 2]], dtype=float)
vals, V = np.linalg.eig(B)
D = np.diag(vals)
print(f"Original:\n{B}")
print(f"V @ D @ V^-1:\n{V @ D @ np.linalg.inv(V)}")
