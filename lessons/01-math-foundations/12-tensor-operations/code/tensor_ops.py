import numpy as np

# 1 khoi tao va xem shape, strides

t = np.arange(12, dtype=np.float32).reshape(3, 4)
print("---- 1. Tensor goc ----")
print("Shape:", t.shape)
print("Strides:", t.strides)

# 2 Reshape và Transpose
r = t.reshape(4, 3)
print("\n---- 2 . Sau khi Reshape (4,3) ----")
print(r)

tr = t.T
print("\n --- 3. Sau khi Transpose(.T) ----")
print("Shape:", tr.shape)

# 3 Broadcasting
bias = np.array([10, 20, 30, 10], dtype=np.float32)  # shape(4,)
broadcasted = t + bias
print("\n----- 4 Sau khi broadcasting cong voi bias (3,4) + (4,) ----")
print(broadcasted)

# 4 nhan ma tran bang einsum (tuong duong A@B)
a = np.array([[1, 2], [3, 4]], dtype=np.float32)
b = np.array([[5, 6], [7, 8]], dtype=np.float32)
matmul_result = np.einsum('ik,kj->ij', a, b)
print("\n--- 5. ket qua Einsum Matrix Multiplication")
print(matmul_result)
