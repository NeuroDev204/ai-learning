import math
from transformations import rotation_2d, scaling_2d,shearing_2d, mat_vec_mul, mat_mul, det_2x2

print("\n===== BAI TAP 3 =====")
R = rotation_2d(math.radians(30))
S = scaling_2d(1.5, 0.8)
H = shearing_2d(0.3, 0)

#xoay truoc, roi co giang, roi nghieng: doc tu phai sang trai
M = mat_mul(H, mat_mul(S, R))
for k in range(8):
    goc = 2 * math.pi * k / 8
    p = [math.cos(goc), math.sin(goc)]
    q = mat_vec_mul(M, p)
    print(f"({p[0]:6.3f}, {p[1]:6.3f}) -> ({q[0]:6.3f}, {q[1]:6.3f})")

print("det(M) =", round(det_2x2(M), 6))
print("det(R)*det(S)*det(H) =", round(det_2x2(R) * det_2x2(S) * det_2x2(H), 6))
