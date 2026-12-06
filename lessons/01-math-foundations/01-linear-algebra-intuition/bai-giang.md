# Phase 1, Bài 1: Trực giác đại số tuyến tính

Bài gốc: upstream/phases/01-math-foundations/01-linear-algebra-intuition/ · Loại: Learn · ~60 phút

Ý chính: mọi mô hình AI về bản chất là phép nhân ma trận. Cần hiểu các phép tính này làm gì về hình học, rồi tự viết code.

## Khái niệm
- **Vector**: danh sách số, là toạ độ trong không gian (mũi tên từ gốc). Trong AI: embedding của từ (768 số), ảnh (hàng triệu số), người dùng (vector sở thích). Độ dài = căn(tổng bình phương).
- **Ma trận**: phép biến đổi vector thành vector khác (xoay, co giãn, chiếu). Trọng số mạng nơ-ron là ma trận. Xoay 90°: [3,1] → [-1,3].
- **Dot product** a·b = tổng a_i·b_i. Dương: cùng hướng; 0: vuông góc; âm: ngược hướng. a=[1,2,3], b=[4,5,6] → 32. **Cosine similarity** = dot / (|a||b|), từ -1 đến 1 (ở ví dụ: 0.9746). Là nền của tìm kiếm, gợi ý, RAG.
- **Độc lập tuyến tính**: không vector nào viết được thành tổ hợp của các vector còn lại. [1,0,0],[0,1,0],[2,1,0] phụ thuộc vì v3 = 2·v1 + v2, chỉ tạo mặt phẳng 2 chiều. Feature phụ thuộc làm hồi quy không có nghiệm duy nhất.
- **Basis**: tập độc lập tối thiểu tạo ra cả không gian; số vector = số chiều.
- **Rank**: số cột (hàng) độc lập. [[1,2],[2,4]] có rank 1. Rank thấp = mất thông tin, không đảo ngược được.
- **Projection**: proj_b(a) = (a·b)/(b·b) · b. Chiếu [3,4] lên [1,0] = [3,0]; phần dư [0,4] vuông góc với b. Dùng trong hồi quy, PCA, attention.
- **Gram-Schmidt**: biến vector độc lập thành hệ trực chuẩn (độ dài 1, từng cặp vuông góc) bằng cách trừ dần các phép chiếu. Nền của phân rã QR.
- **LoRA**: thay vì cập nhật ma trận 4096×4096 (~16 triệu tham số), cập nhật hai ma trận 4096×16 và 16×4096 (~131 nghìn tham số), giả định thay đổi nằm trong không gian 16 chiều (rank thấp).

## Đã chạy thật (code/vectors.py, Python thuần)
a·b = 32, |a| = 3.7417, cosine = 0.9746; góc [1,0] và [0,1] = 90°; Gram-Schmidt cho tích vô hướng các cặp = 0 và độ dài = 1; rank [[1,2],[2,4]] = 1.

## Ghi chú môi trường
Phần "Use It" dùng NumPy, máy chưa cài. Cài khi cần: `uv venv` + `uv pip install numpy`.
