# Ghi chú: Phase 1, Bài 8

## Trạng thái hiện tại (2026-12-08) — ĐỌC KHI HỌC TIẾP
- Đã giảng lý thuyết (GD, learning rate, batch/SGD/mini-batch, momentum, Adam, lịch learning rate, lồi/không lồi, điểm yên ngựa) và đưa code 5 bước cho người học gõ vào `code/optimizers.py`.
- Kết quả mong đợi (5000 bước, start (-1, 1)): GD x=0.798131 y=0.636104 loss=0.04083385; SGD+M x=0.940412 y=0.884127 loss=0.00355685; Adam x=0.999992 y=0.999984 loss=0.00000000.
- `optimizers.py` chạy đúng (2026-12-08). Lỗi lần đầu: trong Adam cập nhật `self.m` dùng `self.v` → OverflowError.
- Việc tiếp theo: bài tập 1-4 (cho chọn xem lời giải / bỏ qua); ghi bai-giang/on-tap; `progress.py done`; xuất nhật ký since 2026-12-08T15:48:00Z.
- Người học thường bỏ qua câu hỏi ôn và bài tập.

## Lỗi người học gặp
- Ghép nhầm biến giữa hai khối giống nhau (m/v trong Adam) — cùng kiểu lỗi bài 2.
