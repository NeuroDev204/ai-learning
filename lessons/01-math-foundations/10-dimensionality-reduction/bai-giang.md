# Phase 1, Bài 10: Giảm chiều dữ liệu (Dimensionality Reduction)

Bài gốc: upstream/phases/01-math-foundations/10-dimensionality-reduction/ · Loại: Build · ~75 phút

## Mục tiêu
- Hiểu "lời nguyền số chiều".
- Tự viết PCA từ đầu bằng NumPy và so với scikit-learn.
- Chọn số chiều k bằng explained variance; đo lỗi tái tạo.
- Biết khi nào dùng PCA, t-SNE, UMAP, kernel PCA.

## Lý thuyết
- Lời nguyền số chiều: khoảng cách mất ý nghĩa, thể tích dồn ra các góc, cần dữ liệu tăng theo cấp số mũ.
- PCA (ví dụ chụp ảnh bút chì từ góc tốt nhất): căn giữa → ma trận hiệp phương sai → vector riêng (`eigh`) → sắp xếp theo trị riêng giảm dần → chiếu lên k hướng đầu.
- Hiệp phương sai: dương = cùng tăng, âm = ngược chiều, ~0 = không liên quan. Ma trận đối xứng nên vector riêng vuông góc.
- Explained variance ratio = trị riêng / tổng trị riêng. Chọn k khi tổng tích luỹ đạt ~95%, hoặc tại "khuỷu tay".
- Tái tạo: X_back = Z @ components + mean; lỗi tái tạo = MSE(X, X_back).
- t-SNE: giữ quan hệ hàng xóm (khớp bằng KL), perplexity 5–50; khoảng cách giữa các cụm vô nghĩa; chậm, mỗi lần chạy khác nhau.
- UMAP: giống t-SNE nhưng nhanh hơn và giữ cấu trúc toàn cục tốt hơn.
- Kernel PCA: PCA trong không gian đặc trưng do kernel tạo ra (kernel trick); tách được hai vòng tròn lồng nhau; tốn bộ nhớ n×n.
- Quy tắc: PCA để nén/tiền xử lý; t-SNE/UMAP để vẽ.

## Code
- `code/pca.py`: lớp PCA (fit, transform, fit_transform). Dữ liệu 3D có cột thừa → 2D giữ 99.93% phương sai.
- `code/chon_k.py`: 10 cột trộn từ 3 nguồn thật; k=3 giữ 99.80%; lỗi tái tạo k=1 1.1964, k=3 0.0066, k=5 0.0043.
- `code/mnist_pca.py`: MNIST 5000 ảnh; 50 chiều giữ 82.91%, 2 chiều 17.27%; PCA tự viết khớp sklearn (chênh 0); kNN trên bản đồ 2D: PCA 43.90%, t-SNE 92.94%.
- `code/pca_classifier.py`: PCA + LogisticRegression; đỉnh ở k=50 (89.9%), giảm khi k lớn hơn (quá khớp). Số lệch nhẹ mỗi lần chạy vì SklearnPCA dùng solver ngẫu nhiên.

## Môi trường
- Cài scikit-learn 1.9.1 vào `.venv` bằng `uv pip install --python .venv/bin/python3 scikit-learn` (`.venv` không có pip).
- Không cài pandas: dùng `fetch_openml(..., parser="liac-arff")`. MNIST lưu ở `~/scikit_learn_data` (15 MB, ngoài repo).
- Bỏ qua UMAP (cần `umap-learn`).

## Bài tập
- Người học bỏ qua (inverse_transform + lỗi tái tạo theo k — đã làm phần lớn trong chon_k.py; t-SNE perplexity 5/30/100; make_classification 5 đặc trưng thật).
