# Phase 1, Bài 4: Giải tích cho Machine Learning

Bài gốc: upstream/phases/01-math-foundations/04-calculus-for-ml/ · Loại: Learn · ~60 phút

Ý chính: đạo hàm cho biết "đi hướng nào là xuống dốc". Đó là tất cả những gì mạng nơ-ron cần để học.

## Khái niệm
- **Đạo hàm** f'(x): đổi x một chút xíu thì y đổi bao nhiêu = độ dốc của tiếp tuyến. f(x)=x²: f'(x)=2x; tại x=0 độ dốc 0 (đáy bát), x=2 độ dốc 4.
- **Đạo hàm số** (central difference): (f(x+h) − f(x−h)) / 2h, h≈1e-7. **Đạo hàm giải tích**: công thức tính tay, chính xác, nhanh.
- **Đạo hàm riêng**: giữ các biến khác cố định, chỉ đạo hàm theo một biến. f=x²+3xy+y² → ∂f/∂x=2x+3y, ∂f/∂y=3x+2y.
- **Gradient**: vector gồm mọi đạo hàm riêng, chỉ hướng tăng nhanh nhất. Muốn giảm hàm thì đi ngược gradient.
- **Gradient descent**: w_mới = w_cũ − lr × dL/dw. **Learning rate** (lr) là cỡ bước: quá lớn thì vọt qua, quá nhỏ thì bò chậm.
- **Quy tắc chuỗi**: y=f(g(x)) → dy/dx = f'(g(x))·g'(x). Mạng nơ-ron là chuỗi hàm; **backpropagation** là quy tắc chuỗi áp dụng từ output về input.
- Đạo hàm hay gặp: x² → 2x; wx+b theo w → x, theo b → 1; eˣ → eˣ; ln x → 1/x; sigmoid → s(1−s).
- **Hessian**: ma trận đạo hàm bậc hai, đo độ cong. Tại điểm gradient=0: trị riêng đều dương = cực tiểu, đều âm = cực đại, lẫn dấu = điểm yên ngựa. Newton dùng Hessian nên hội tụ nhanh nhưng tốn O(N³); Adam xấp xỉ rẻ hơn, là mặc định trong deep learning.
- **Taylor**: f(x+h) ≈ f(x) + f'(x)h + ½f''(x)h². Bậc 1 = gradient descent; bậc 2 = Newton. Bước nhỏ thì xấp xỉ đúng, nên lr nhỏ an toàn hơn.
- **Tích phân**: diện tích dưới đường cong. Trong ML: xác suất từ hàm mật độ, kỳ vọng, KL divergence, hằng số chuẩn hoá.
- **Jacobian**: khi hàm nhận vector trả vector, đạo hàm là ma trận m×n.

## Kết quả đã chạy thật (code/derivatives.py gốc)
- Đạo hàm số khớp giải tích tới ~1e-9 cho x², x³, sin, eˣ, 1/x tại x=2.
- Gradient tại (1,2) của x²+3xy+y² = [8, 7].
- Gradient descent trên x² từ x=5, lr=0.1: sau 20 bước x≈0.0576 (đích 0).
- Trên x²+y² từ (4,3): sau 30 bước ≈(0.005, 0.0037).
- Hessian của x²−y² có trị riêng 2 và −2 (yên ngựa); x²+y² có 2 và 2 (cực tiểu).
