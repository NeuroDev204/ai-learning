# Ghi chú: Phase 1, Bài 6

## Trạng thái hiện tại (cập nhật 2026-12-08)
- Bài đã xong: probability.py và softmax.py chạy đúng, khớp lần chạy kiểm của gia sư.
- Người học bỏ qua câu hỏi kiểm tra và bài tập.
- Không dùng matplotlib: biểu đồ vẽ bằng dấu # trong terminal (text_histogram).

## Lỗi người học gặp trong bài
- Thiếu dòng print sau khi tính `picks`.
- Chép nhầm biểu thức của dòng phía trên (`(h - m) ** 2` thay vì `1`) khi đếm.
- `total += 0` thay vì `total += p` (mốc cộng dồn toàn 0).
- Sửa xong nhưng chưa lưu file.
- Gọi nhầm hàm/biến (`log_softmax(logits)` thay vì `softmax(big)`).
→ Lỗi chủ yếu do chép nhầm dòng liền kề; nhắc người học so từng dòng khi gõ.

## Ghi nhớ
- E[X] = Σ x·p; Var = Σ p·(x − E[X])².
- Softmax: trừ max trước exp.
- Cross-entropy = −log P(đáp án đúng).
