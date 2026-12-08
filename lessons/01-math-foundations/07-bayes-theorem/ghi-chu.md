# Ghi chú: Phase 1, Bài 7

Bài gốc: upstream/phases/01-math-foundations/07-bayes-theorem/

## Trạng thái hiện tại (cập nhật 2026-12-08) — ĐỌC KHI HỌC TIẾP
- Đã giảng: Phần 1 (định lý Bayes, xét nghiệm 0.98%, thư rác 95.5%), Phần 2 (`code/bayes.py`, chạy đúng; dương tính 2 lần → 49.5%), Phần 3 (Naive Bayes, MLE, Laplace smoothing, log; `code/naive_bayes.py` chạy đúng), Phần 4 (MLE vs MAP = regularization, phân phối Beta, A/B test).
- Đang dừng ở: người học CHƯA gõ `code/beta_ab.py` (Phần 4). Code đã đưa trong chat gồm beta_update, beta_mean, mle, map_estimate, prob_b_better (random.betavariate, seed 0). Kết quả mong đợi: Beta(8,4) 0.667 → Beta(13,9) 0.591; MLE 0.700, MAP Beta(2,2) 0.667, MAP Beta(50,50) 0.519; A mean 0.051, B mean 0.066, P(B tốt hơn A) ≈ 0.92 (bản code đưa lại ngày 2026-12-08 cho 0.924; < 0.95 nên cần thêm dữ liệu). Code đầy đủ đã đưa lại trong chat 2026-12-08 vì bản cũ không lưu trong repo.
- Việc tiếp theo: người học gõ `beta_ab.py`, chạy so kết quả; rồi đóng bài (Phần 5 là tổng kết; bài tập cho chọn xem lời giải / bỏ qua), ghi bai-giang/on-tap, `progress.py done`, xuất nhật ký với since 2026-12-08T08:18:15Z.
- Người học không muốn câu hỏi kiểm tra; thường bỏ qua bài tập.

## Lỗi người học gặp trong bài
- `naive_bayes.py`: gõ `probs` (cả từ điển) thay vì `prob` trong print của show_top_words.

## Ghi chú cho gia sư
- `show_top_words` sắp xếp với key `(-x[1], x[0])` (khác bản gốc) để thứ tự các chữ bằng điểm ổn định giữa các lần chạy.
