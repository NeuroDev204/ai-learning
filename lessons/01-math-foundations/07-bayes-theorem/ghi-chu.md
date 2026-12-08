# Ghi chú: Phase 1, Bài 7

Bài gốc: upstream/phases/01-math-foundations/07-bayes-theorem/

## Trạng thái hiện tại (2026-12-08)
- Bài đã xong: bayes.py, naive_bayes.py, beta_ab.py chạy đúng. Bỏ qua bài tập 2, 3 và câu hỏi ôn.

## Lỗi người học gặp trong bài
- `naive_bayes.py`: gõ `probs` (cả từ điển) thay vì `prob` trong print của show_top_words.

## Ghi chú cho gia sư
- `show_top_words` sắp xếp với key `(-x[1], x[0])` (khác bản gốc) để thứ tự các chữ bằng điểm ổn định giữa các lần chạy.
