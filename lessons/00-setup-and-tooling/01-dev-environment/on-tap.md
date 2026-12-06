# Ôn tập: Bài 1

## Câu hỏi và đáp án
1. **4 tầng và vì sao cài từ dưới lên?** Nền móng hệ thống → trình quản lý gói → runtime ngôn ngữ → thư viện AI. Tầng trên cần tầng dưới có sẵn (không có Python thì không cài được PyTorch).
2. **Virtual environment giải quyết gì?** Cô lập thư viện của mỗi dự án để không xung đột phiên bản. Ví dụ: dự án A cần `numpy` 1.x, dự án B cần 2.x; mỗi dự án có venv riêng nên cả hai chạy được.
3. **GPU khác CPU?** CPU có ít lõi mạnh, xử lý tốt việc tuần tự và đa dạng. GPU có hàng nghìn lõi đơn giản làm cùng một kiểu phép tính cho nhiều dữ liệu cùng lúc. Huấn luyện AI chủ yếu là phép nhân ma trận lặp đi lặp lại nên GPU nhanh hơn nhiều. (Lưu ý: CPU hiện đại cũng song song được, nhưng chỉ vài đến vài chục lõi.)
4. **Chưa có Julia có chặn bài sau không?** Không. Julia là tùy chọn, chỉ dùng ở phần toán Phase 1; verify.py cũng không yêu cầu nó để bắt đầu.

## Kết quả của người học
- Câu 1: đúng 4 tầng; chưa nêu lý do cài từ dưới lên (đã bổ sung).
- Câu 2: đúng.
- Câu 3: đúng ý chính; bổ sung chi tiết về số lõi.
- Câu 4: đúng đáp án "không"; chưa nêu lý do (đã bổ sung).
