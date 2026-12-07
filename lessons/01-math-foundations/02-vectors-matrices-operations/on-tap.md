# Ôn tập: 01-math-foundations/02-vectors-matrices-operations

Bài gốc: upstream/phases/01-math-foundations/02-vectors-matrices-operations/

## Câu hỏi và đáp án
1. **A 5×3, B 3×7: A @ B? B @ A?** A @ B được, cỡ 5×7 (3 = 3). B @ A không được vì 7 ≠ 5.
2. **`A * B` khác `A @ B`?** `*` nhân ô cùng vị trí: ô [0][0] = a00·b00. `@` lấy hàng × cột: ô [0][0] = a00·b00 + a01·b10.
3. **det = 0 nghĩa là gì?** Ma trận ép bẹp không gian xuống ít chiều hơn (ví dụ mặt phẳng thành đường thẳng), suy biến (singular), không có nghịch đảo.
4. **Vai trò W, b, relu?** W: mức coi trọng mỗi đầu vào (trọng số); b: điểm cộng cố định (bias); relu: giá trị âm thành 0, dương giữ nguyên, tạo tính phi tuyến.

## Kết quả của người học
- Người học chọn bỏ qua câu hỏi ôn; đáp án do gia sư cung cấp. Nên hỏi lại câu 1 và 2 khi gặp lỗi shape ở các bài sau.
