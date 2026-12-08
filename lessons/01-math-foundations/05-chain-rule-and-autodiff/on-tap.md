# Ôn tập: 01-math-foundations/05-chain-rule-and-autodiff

Bài gốc: upstream/phases/01-math-foundations/05-chain-rule-and-autodiff/

## Câu hỏi và đáp án (người học bỏ qua phần hỏi; đáp án do gia sư ghi)
1. **Quy tắc chuỗi cho y = sin(x²)?** dy/dx = cos(x²) · 2x.
2. **Vì sao backprop dùng chế độ ngược?** Một lượt ngược cho gradient theo mọi trọng số; mạng có rất nhiều trọng số nhưng chỉ một loss.
3. **Vì sao `_backward` dùng `+=`?** Một nút có thể được dùng ở nhiều chỗ; gradient từ các nhánh phải cộng lại.
4. **Vì sao phải đặt `p.grad = 0` mỗi vòng huấn luyện?** Nếu không, gradient vòng trước cộng dồn sang vòng sau.
5. **Vì sao XOR cần lớp ẩn?** Hai lớp điểm nằm chéo nhau, không tách được bằng một đường thẳng.
6. **Gradient checking dùng khi nào?** Khi thêm phép mới hoặc khi mạng không học; không dùng khi huấn luyện thật vì chậm.
