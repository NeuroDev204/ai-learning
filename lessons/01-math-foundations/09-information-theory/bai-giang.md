# Phase 1, Bài 9: Lý thuyết thông tin (Information Theory)

Bài gốc: upstream/phases/01-math-foundations/09-information-theory/ · Loại: Learn · ~60 phút

## Mục tiêu
- Entropy, cross-entropy, KL divergence và quan hệ giữa chúng.
- Giảm cross-entropy = tăng log-likelihood (MLE).
- Mutual information để xếp hạng đặc trưng.
- Perplexity = số lựa chọn hiệu dụng của mô hình.

## Lý thuyết
- Độ bất ngờ I(x) = −log₂ p(x) (bit; log tự nhiên → nat). Chắc chắn: 0; đồng xu: 1; xúc xắc ra 6: 2.58; 1/1000: 9.97.
- Entropy H(P) = −Σ p log p = độ bất ngờ trung bình. Đồng xu cân 1 bit, đồng xu 99% ngửa 0.08 bit. Giới hạn nén.
- Cross-entropy H(P,Q) = −Σ p log q: thật theo P, đoán theo Q. Với nhãn one-hot = −log q(lớp đúng).
- KL(P‖Q) = H(P,Q) − H(P) ≥ 0, = 0 khi Q = P; không đối xứng. Giảm cross-entropy = giảm KL (H(P) cố định). Dùng trong VAE, distillation, RLHF.
- Perplexity = e^loss: đoán bừa 3 lớp → 3; tự tin đúng → 1.
- Cross-entropy trung bình = NLL; giảm CE = MLE.
- Mutual information I(X;Y) = H(X) − H(X|Y) = Σ p(x,y) log(p(x,y) / p(x)p(y)); ≥ 0, = 0 khi độc lập, đối xứng; I(X;X) = H(X). Dùng chọn đặc trưng, cây quyết định.
- Label smoothing: nhãn mềm (1 − ε)·cứng + ε/k, tăng entropy nhãn, chống tự tin thái quá, là regularization.

## Code
- `code/infomation_theory.py` (tên file thiếu chữ r; người học chưa đổi tên): information_content, entropy, cross_entropy, kl_divergence. KL tốt 0.0328, KL kém 1.8651; KL(P‖Q) 1.8651 ≠ KL(Q‖P) 2.0193.
- `code/ce_loss.py`: softmax, cross_entropy_loss, perplexity; CE = NLL = 1.400910 trên 1000 mẫu ngẫu nhiên.
- `code/mutual_info.py`: mutual_information; độc lập 0, liên quan 0.531, giống hệt 1.0, thời tiết/ô 0.397 bit.

## Bài tập
- Người học bỏ qua (entropy bảng chữ cái; cross-entropy tay cho [5.0, 2.0, 0.5] lớp 1; KL không đối xứng — đã minh hoạ ở Phần 2).
