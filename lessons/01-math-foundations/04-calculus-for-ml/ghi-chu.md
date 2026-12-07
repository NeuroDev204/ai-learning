# Ghi chú: Phase 1, Bài 4

## Trạng thái hiện tại (2026-12-07)
- Bài tập 1-3 (người học chọn xem lời giải rồi gõ lại) chạy đúng: f''(2)=12; hội tụ (3,-1); momentum 297 bước so với 1728.
- Bài đã xong (2026-12-07). Người học bỏ qua câu hỏi ôn (đáp án trong `on-tap.md`).
- Code `code/calculus.py` (Bước 1-5) đã chạy đúng (2026-12-07). Lỗi lần đầu: đặt `print` Learned/Actual bên trong vòng for và thiếu dòng in epoch.
- Đã giảng lý thuyết và đưa code cho người học gõ vào `code/calculus.py` (Bước 1-4 và 8 của bài gốc: đạo hàm số, gradient, gradient descent 1D/2D, hồi quy tuyến tính).
- Việc tiếp theo: người học gõ xong thì chạy và so sánh; sau đó bài tập 1-3 (cho lựa chọn tự làm / xem lời giải), câu hỏi ôn, rồi `progress.py done 01-math-foundations/04-calculus-for-ml`.
- Bước 5-7 của bài gốc (so sánh đạo hàm, Hessian, Taylor) là tùy chọn, xem được trong upstream.
- Môi trường: .venv có NumPy 2.5.5 trong repo (nếu máy mới thì `uv venv` + `uv pip install numpy`).
- Submodule `upstream` phải ở đúng commit đã ghim (`git submodule update --init`); phiên này đã khôi phục từ commit lệch.
