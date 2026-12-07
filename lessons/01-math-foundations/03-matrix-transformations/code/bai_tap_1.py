import math
from transformations import  rotation_2d,scaling_2d, shearing_2d, mat_vec_mul

print("\n========== BAI TAP 1 ===========")
square = [[0, 0], [1, 0], [1, 1], [0, 1]]
def khoang_cach(p, q):
    return math.sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)

def cac_khoang_cach(pts):
    #4 canh + 2 duong cheo
    cap = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (1, 3)]
    return [khoang_cach(pts[i], pts[j]) for i, j in cap]

phep = {
    "Xoay 45": rotation_2d(math.pi / 4),
    "Co gian (2, 0.5)": scaling_2d(2, 0.5),
    "Nghieng kx=1": shearing_2d(1, 0)
}
for ten, M in phep.items():
    moi = [mat_vec_mul(M, p) for p in square]
    print(ten, [[round(x, 4) for x in p] for p in moi])

xoay = [mat_vec_mul(rotation_2d(math.pi / 4), p) for p in square]
truoc = cac_khoang_cach(square)
sau = cac_khoang_cach(xoay)

print("Truoc: ", [round(d, 4) for d in truoc])
print("Sau: ", [round(d, 4) for d in sau])
print("Xoay giu khoang cach?", all(abs(a - b) < 1e-9 for a, b in zip(truoc, sau)))

