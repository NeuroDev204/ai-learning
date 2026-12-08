# Ôn tập: Phase 1, Bài 7

Người học không làm câu hỏi ôn và bỏ qua bài tập 2, 3 (2026-12-08).

## Bài tập
1. Dương tính 2 lần (99%, 1/10.000): 49.5% (đã làm trong bayes.py).
2. Smoothing 0.01 → 10.0: smoothing lớn kéo xác suất các từ về gần nhau; smoothing = 0 thì từ chỉ có trong ham có P(từ|spam) = 0, log(0) lỗi, một từ quyết định toàn bộ. (bỏ qua)
3. Thêm đặc trưng độ dài tin nhắn: ước lượng P(ngắn|spam), P(ngắn|ham) và cộng log của nó vào điểm. (bỏ qua)
4. MAP 7/10, Beta(2,2): 0.667 so với MLE 0.700 (đã làm trong beta_ab.py).
