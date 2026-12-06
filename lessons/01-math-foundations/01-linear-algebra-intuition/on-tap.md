# Ôn tập: Phase 1, Bài 1

## Câu hỏi và đáp án
1. **Vector là gì? Ví dụ trong AI.** Danh sách số chỉ toạ độ trong không gian. Ví dụ: embedding của một từ là vector 768 số mô tả nghĩa của từ.
2. **Dot product dương / 0 / âm?** Cùng hướng (giống nhau) / vuông góc (không liên quan) / ngược hướng.
3. **Vì sao [1,0,0], [0,1,0], [2,1,0] phụ thuộc? Bao nhiêu chiều?** Vì [2,1,0] = 2·[1,0,0] + [0,1,0]. Cả ba nằm trong mặt phẳng xy nên chỉ tạo không gian 2 chiều.
4. **Chiếu [3,4] lên [1,0]?** Được [3,0] (bỏ thành phần y). Phần dư [0,4] vuông góc với [1,0] (dot = 0).
5. **LoRA tiết kiệm gì?** Số tham số cần huấn luyện: ~131 nghìn thay vì ~16 triệu cho một ma trận 4096×4096, vì giả định thay đổi có rank thấp (16).

## Kết quả của người học
- Câu 1: đúng định nghĩa, chưa nêu ví dụ AI (đã bổ sung).
- Câu 2: đúng cả ba trường hợp.
- Câu 3, 4, 5: người học chưa trả lời và chọn đi tiếp; đáp án do gia sư cung cấp. Nên ôn lại khi gặp PCA và LoRA.
