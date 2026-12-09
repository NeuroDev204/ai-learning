import numpy as np


def compress_image_svd(image_matrix, k):
    U, S, Vt = np.linalg.svd(image_matrix, full_matrices=False)
    return U[:, :k] @ np.diag(S[:k]) @ Vt[:k, :]


rows, cols = 200, 300
y, x = np.mgrid[0:rows, 0:cols]
anh_that = (x / cols
            + 1.0 * ((x - 150) ** 2 + (y - 100) ** 2 < 60 ** 2)
            + 0.5 * ((x > 20) & (x < 80) & (y > 30) & (y < 170)))

np.random.seed(42)
nhieu = np.random.randn(rows, cols)

for ten, image in [("Anh co cau truc", anh_that), ("Nhieu ngau nhien", nhieu)]:
    print(ten)
    for k in [1, 5, 10, 20, 50]:
        compressed = compress_image_svd(image, k)
        error = np.linalg.norm(image - compressed) / np.linalg.norm(image)
        ratio = k * (rows + cols + 1) / (rows * cols)
        print(f"k={k:>3d} error={error:.4f} storage={ratio:.1%}")
