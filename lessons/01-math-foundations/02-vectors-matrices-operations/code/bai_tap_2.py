from matrix_ops import Matrix
import numpy as np

A = Matrix([[2, 0, 1], [1, 3, 2], [1, 1, 2]])
A_inv = A.inverse_3x3()
print("det =", A.determinant())
print("A_inv =", A_inv.data)
print("A @ A_inv", (A @ A_inv).data)

np_inv = np.linalg.inv(np.array(A.data))
print("Khop Numpy?", np.allclose(np.array(A_inv.data), np_inv, atol=1e-9))

