# Phase 1, Bài 6: Xác suất và phân phối (Probability and Distributions)

Bài gốc: upstream/phases/01-math-foundations/06-probability-and-distributions/ · Loại: Learn · ~75 phút

## Mục tiêu
- PMF/PDF của Bernoulli, Categorical, Poisson, Uniform, Normal.
- Kỳ vọng, phương sai; vì sao phân phối chuẩn có mặt khắp nơi (CLT).
- Softmax và log-softmax với mẹo trừ max.
- Cross-entropy loss từ logits.

## Lý thuyết
- Không gian mẫu, biến cố, xác suất trong [0, 1]; 3 tiên đề (không âm, tổng = 1, cộng khi loại trừ nhau).
- Xác suất có điều kiện P(A | B) = P(A và B) / P(B). Ví dụ P(K | lá hình) = 4/12 = 1/3. Độc lập: P(A và B) = P(A)·P(B). Mô hình ngôn ngữ = P(từ tiếp | từ trước).
- PMF (rời rạc, đọc xác suất trực tiếp) vs PDF (liên tục, xác suất = diện tích dưới đường cong; giá trị PDF có thể > 1).
- Bernoulli (2 lớp), Categorical (nhiều lớp, đầu ra softmax), Uniform (khởi tạo), Normal μ/σ (68–95–99.7), Poisson λ (đếm sự kiện hiếm).
- E[X] = Σ giá trị × xác suất (xúc xắc 3.5); Var = Σ p·(x − E[X])², SD = √Var (xúc xắc 2.9167 / 1.7078). Loss là kỳ vọng của sai số.
- Lấy mẫu: random.random() là gốc; categorical = vòng quay với mốc cộng dồn; Box-Muller cho phân phối chuẩn.
- CLT: trung bình của nhiều biến độc lập → hình chuông, bất kể phân phối gốc.
- Softmax = exp(zᵢ) / Σ exp(zⱼ); trừ max trước exp để không tràn số (kết quả không đổi).
- Log xác suất: nhân thành cộng, tránh underflow (0.01^500 = 0.0 nhưng 500·log 0.01 = −2302.59).
- Cross-entropy = −log P(đáp án đúng): đúng & tự tin → loss nhỏ (0.417), sai → loss lớn (2.317).

## Code
- `code/probability.py`: factorial, conditional_probability, các hàm PMF/PDF, expected_value, variance, sample_bernoulli, sample_categorical, sample_normal_box_muller, demonstrate_clt, text_histogram (biểu đồ bằng dấu #).
- `code/softmax.py`: softmax, log_softmax, cross_entropy_loss, minh hoạ tràn số và underflow.

## Bài tập
- Người học bỏ qua 4 bài tập (phân phối mũ bằng inverse transform; bảng đồng thời 2 xúc xắc; cross-entropy 5 lớp ≈ 0.421; log xác suất câu 50 từ ≈ −230.26).
