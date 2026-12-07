import random
from matrix_ops import Matrix, relu_matrix

random.seed(0)

def ngau_nhien(m, n):
    return Matrix([[random.uniform(-1, 1) for _ in range(n)] for _ in range(m)])

x = Matrix([[1.0], [2.0], [3.0]])
W1 = ngau_nhien(4, 3)
b1 = ngau_nhien(4, 1)
W2 = ngau_nhien(2, 4)
b2 = ngau_nhien(2, 1)

h = relu_matrix(W1 @ x + b1)
y = W2 @ h + b2

assert x.shape == (3, 1)
assert h.shape == (4, 1)
assert y.shape == (2, 1)

print("h (lop an) =", h)
print("y (dau ra) =", y)
print("tat ca shape dau dung!")
