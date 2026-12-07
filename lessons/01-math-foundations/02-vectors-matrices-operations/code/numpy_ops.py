import numpy as np

A = np.array([[1, 2], [3,4]])
B = np.array([[5, 6], [7, 8]])

print("A + B =\n", A + B)
print("A * B (từng phần tử) =\n", A * B)
print("A @ B (nhân ma trận) =\n", A @ B)
print("A.T =\n", A.T)
print("det(A) =", np.linalg.det(A))
print("inv(A) =\n", np.linalg.inv(A))
print("I =\n", np.eye(3))

#Lớp mạng nơ-ron, cùng số liệu với matrix_ops.py
W = np.array([[0.2, -0.5, 0.1],
              [0.7, 0.3, -0.4]])
x = np.array([1.0, 2.0, 3.0])
b = np.array([0.1, -0.2])
print("relu(W @ x + b =",np.maximum(0, W @ x + b))
