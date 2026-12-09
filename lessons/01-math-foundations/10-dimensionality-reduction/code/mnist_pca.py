import time

import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.decomposition import PCA as SklearnPCA
from sklearn.manifold import TSNE
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier

from pca import PCA

mnist = fetch_openml("mnist_784", version=1, as_frame=False, parser="liac-arff")
X = mnist.data[:5000].astype(float)
y = mnist.target[:5000].astype(int)
print(f"X: {X.shape}, y: {y.shape}")

pca50 = PCA(n_components=50).fit(X)
print(f"50 chieu giu {sum(pca50.explained_variance_ratio_):.2%} phuong sai")

pca2 = PCA(n_components=2)
X2 = pca2.fit_transform(X)
print(f"2 chieu giu {sum(pca2.explained_variance_ratio_):.2%} phuong sai")

sk = SklearnPCA(n_components=2, svd_solver="full")
X2_sk = sk.fit_transform(X)
print(f"Ti le cua ban: {pca2.explained_variance_ratio_}")
print(f"Ty le sklearn: {sk.explained_variance_ratio_}")
diff = np.abs(np.abs(X2) - np.abs(X2_sk))
print(f"Chenh lech lon nhat: {diff.max():.10f}")

t0 = time.time()
X_tsne = TSNE(n_components=2, perplexity=30, random_state=42).fit_transform(X)
print(f"t-SNE: {X_tsne.shape}, mat {time.time() - t0:.1f}s")
for ten, Z in [("PCA 2D", X2), ("t-SNE 2D", X_tsne)]:
    acc = cross_val_score(KNeighborsClassifier(5), Z, y, cv=5).mean()
    print(f"{ten}: doan dung chu so nho hang xom = {acc:.2%}")
