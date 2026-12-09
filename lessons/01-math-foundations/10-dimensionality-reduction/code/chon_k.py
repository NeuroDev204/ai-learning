import numpy as np

from pca import PCA

np.random.seed(0)
n = 300
z = np.random.normal(0, 1, (n, 3))  # 3 chieu that
mix = np.random.normal(0, 1, (3, 10))
X = z @ mix + np.random.normal(0, 0.1, (n, 10))

full = PCA(n_components=10).fit(X)
cum = np.cumsum(full.explained_variance_ratio_)
for k, c in enumerate(cum, 1):
    print(f"k={k:2d} tich luy = {c:.4f}" + "#" * int(c * 40))
k95 = int(np.argmax(cum >= 0.95)) + 1
print(f"So chieu can de giu 95%: {k95}")

for k in [1, 2, 3, 4, 5]:
    p = PCA(n_components=k).fit(X)
    Z = p.transform(X)
    X_back = Z @ p.components + p.mean
    err = np.mean((X - X_back) ** 2)
    print(f"k={k}: loi tai tao (MSE) = {err:.4f}")
