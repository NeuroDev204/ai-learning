import numpy as np
from transformations import eigenvalues_2x2

print("\n====== BAI TAP 2 ========")
A = [[4, 2], [1, 3]]
tu_viet = eigenvalues_2x2(A)
print("Tu viet: ", tu_viet)
print("NumPy: ", np.linalg.eigvals(np.array(A, dtype=float)))
print("Tong =", sum(tu_viet), "(trace = 7)")
print("Tich =", tu_viet[0] * tu_viet[1], "(det = 10)")

