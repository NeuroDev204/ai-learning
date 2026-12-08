# Ôn tập: 01-math-foundations/06-probability-and-distributions

Bài gốc: upstream/phases/01-math-foundations/06-probability-and-distributions/

## Câu hỏi và đáp án (người học bỏ qua phần hỏi; đáp án do gia sư ghi)
1. **PMF khác PDF thế nào?** PMF cho xác suất từng giá trị rời rạc; PDF là mật độ cho biến liên tục, xác suất = diện tích trong một khoảng, giá trị PDF có thể > 1.
2. **E[X] của xúc xắc?** 3.5 (không bao giờ tung ra được, là trung bình dài hạn).
3. **CLT nói gì?** Trung bình của nhiều biến độc lập có dạng hình chuông, bất kể phân phối gốc.
4. **Vì sao softmax trừ max?** Tránh exp tràn số; kết quả không đổi vì tỉ lệ giữ nguyên.
5. **Vì sao dùng log xác suất?** Tích nhiều số nhỏ bị làm tròn thành 0; log đổi tích thành tổng.
6. **Cross-entropy phạt gì?** Phạt nặng khi mô hình gán xác suất thấp cho đáp án đúng: −log p lớn khi p nhỏ.
