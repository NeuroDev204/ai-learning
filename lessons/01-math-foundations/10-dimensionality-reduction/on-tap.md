# Ôn tập: 01-math-foundations/10-dimensionality-reduction

Bài gốc: upstream/phases/01-math-foundations/10-dimensionality-reduction/

## Câu hỏi và đáp án (người học bỏ qua phần hỏi; đáp án do gia sư ghi)
1. **Vì sao nhiều chiều lại có hại?** Khoảng cách giữa các điểm gần như bằng nhau, cần dữ liệu tăng theo cấp số mũ.
2. **PCA tìm gì?** Các hướng dữ liệu trải rộng nhất = vector riêng của ma trận hiệp phương sai, xếp theo trị riêng.
3. **Vì sao phải căn giữa trước?** Để hiệp phương sai đo độ trải quanh tâm, và hướng chính đi qua gốc toạ độ.
4. **Chọn k thế nào?** Tổng tích luỹ explained variance đạt ~95%, hoặc tại khuỷu tay.
5. **t-SNE khác PCA ra sao?** t-SNE phi tuyến, giữ hàng xóm, chỉ để vẽ; khoảng cách giữa cụm vô nghĩa. PCA tuyến tính, nhanh, đảo ngược được, dùng để nén.
6. **Vì sao chỉ fit PCA trên tập train?** Fit trên test làm rò rỉ thông tin bài kiểm tra (data leakage).
