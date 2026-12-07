# Ôn tập: Phase 1, Bài 4

Người học bỏ qua câu hỏi ôn (2026-12-07). Đáp án để xem lại:

1. **Đạo hàm cho biết gì?** Tốc độ thay đổi: nhích x một chút thì y đổi bao nhiêu (độ dốc tiếp tuyến). Tại đáy của x² đạo hàm bằng 0.
2. **Gradient chỉ hướng nào?** Hướng tăng nhanh nhất. Muốn giảm loss thì đi ngược gradient.
3. **Công thức gradient descent?** w_mới = w_cũ − lr × dL/dw. lr quá lớn: vọt qua đáy, có thể phân kỳ. lr quá nhỏ: hội tụ rất chậm.
4. **Vì sao w học nhanh, b chậm (y = 2x + 1)?** dL/dw = 2·error·x có nhân x (1 đến 5) nên lớn; dL/db = 2·error nhỏ hơn, nên b nhích ít mỗi bước. 200 epoch với lr = 0.01 chưa đủ để b về 1 (kết quả 2.08x + 0.73).
5. **Backpropagation dựa trên gì?** Quy tắc chuỗi, áp dụng từ loss ngược về từng trọng số.
6. **Vì sao momentum nhanh hơn?** Như viên bi lăn: giữ lại một phần vận tốc cũ nên càng lăn càng nhanh ở đoạn dốc đều. Trên x⁴ − 3x²: 297 bước so với 1728 bước.
