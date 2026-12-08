# Phase 1, Bài 7: Định lý Bayes

Bài gốc: upstream/phases/01-math-foundations/07-bayes-theorem/ · Code: code/bayes.py, code/naive_bayes.py, code/beta_ab.py

## Định lý Bayes
P(A|B) = P(B|A) · P(A) / P(B). Cập nhật niềm tin khi có bằng chứng mới: prior (niềm tin trước) × likelihood (bằng chứng hợp đến đâu) → posterior (niềm tin sau).
- Xét nghiệm chính xác 99%, bệnh 1/10.000: dương tính một lần chỉ 0.98% là bệnh thật, vì bệnh quá hiếm nên phần lớn kết quả dương là báo nhầm. Dương tính lần hai (lấy posterior lần 1 làm prior) → 49.5%.
- Ví dụ thư rác: 95.5%.

## Naive Bayes
- Phân loại văn bản: giả định các từ độc lập với nhau ("naive") nên nhân xác suất từng từ.
- Ước lượng P(từ | lớp) bằng đếm (MLE). Laplace smoothing cộng thêm 1 vào mỗi số đếm để từ chưa gặp không làm cả tích bằng 0.
- Cộng log thay cho nhân nhiều số nhỏ, tránh tràn số (underflow).

## MLE, MAP, Beta, A/B test
- MLE = thành công / số lần thử (chỉ dữ liệu). MAP = (s + α − 1) / (n + α + β − 2) (dữ liệu + prior), giống regularization. 7/10: MLE 0.700; MAP Beta(2,2) 0.667; MAP Beta(50,50) 0.519.
- Beta(α, β): niềm tin về một xác suất, trung bình α/(α+β); cập nhật bằng cộng: Beta(α+s, β+f). Beta(1,1) + 7/3 → Beta(8,4) 0.667; thêm 5/5 → Beta(13,9) 0.591.
- A/B test Bayes (Monte Carlo): A 50/1000, B 65/1000 → P(B tốt hơn A) ≈ 0.92 < 0.95 nên cần thêm dữ liệu.
