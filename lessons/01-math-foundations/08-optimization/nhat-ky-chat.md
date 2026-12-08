## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #10)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: EvU4F68F — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="EvU4F68F" kind="repl-eval" at="2026-12-08T15:48:10.546Z" eval="10" ms="2512" status="settled">
> <result>Bài hiện tại: 01-math-foundations/08-optimization
> 0
> ## main...origin/main
> 8171552 lesson: 01-math-foundations/07-bayes-theorem</result>
> </event>

## Gia sư

*[công cụ: Write]*

## Người học

>

## Gia sư

*[công cụ: Write]*

## Người học

>

## Gia sư

*[công cụ: Read]*

## Người học

>

## Gia sư

*[công cụ: Write]*

## Người học

>

## Gia sư

*[công cụ: Bash]*

## Người học

>

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #11)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: iy18-MPr — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="iy18-MPr" kind="repl-eval" at="2026-12-08T15:48:13.796Z" eval="11" ms="386" status="settled">
> <result>main.jl
> optimizers.py
> 392 docs/en.md
> 287 code/optimizers.py
> Σ 679
> # Optimization
> 
> &gt; Training a neural network is nothing more than finding the bottom of a valley.
> 
> **Type:** Build
> … [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

>

## Gia sư

*[công cụ: Bash]*

## Người học

>

## Gia sư

*[công cụ: Read]*

## Người học

>

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #12)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: eZNSO-u8 — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="eZNSO-u8" kind="repl-eval" at="2026-12-08T15:48:15.579Z" eval="12" ms="106" status="settled">
> <result>    def __init__(self, lr=0.001, beta1=0.9, beta2=0.999, epsilon=1e-8):
>         self.lr = lr
>         self.beta1 = beta1
>         self.beta2 = beta2
>         self.epsilon = epsilon
>      … [đã cắt]

## Gia sư

*[công cụ: Read]*

## Người học

>

## Gia sư

Run the code to get real expected output.

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #13)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: BAjFL8_0 — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="BAjFL8_0" kind="repl-eval" at="2026-12-08T15:48:24.579Z" eval="13" ms="247" status="settled">
> <result>GD     -&gt; x=0.798131, y=0.636104, loss=0.04083385
> SGD+M  -&gt; x=0.940412, y=0.884127, loss=0.00355685
> Adam   -&gt; x=0.999992, y=0.999984, loss=0.00000000</result>
> </event>

## Gia sư

*[công cụ: Write]*

## Người học

>

## Gia sư

*[công cụ: Bash]*

## Người học

>

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #14)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: nusCbbGd — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="nusCbbGd" kind="repl-eval" at="2026-12-08T15:48:31.810Z" eval="14" ms="2051" status="settled">
> <result>ok 5 files changed, 16 insertions(+)
> ok
> ok</result>
> </event>

## Gia sư

*[công cụ: Write]*

## Người học

>

## Gia sư

*[công cụ: Bash]*

## Người học

>

## Gia sư

Bài 7 đã đóng và push lên GitHub (commit `8171552`). Bài tập 2, 3 ghi là bỏ qua.

# Phase 1, Bài 8: Tối ưu hoá (Optimization)

**Ý chính:** huấn luyện mạng nơ-ron chỉ là đi tìm đáy của một thung lũng. Mỗi optimizer là một cách trả lời câu hỏi: làm sao xuống đáy **nhanh hơn và chắc hơn**?

## 1. Lý thuyết

**Tối ưu hoá** là tìm bộ trọng số `w` làm loss `L(w)` nhỏ nhất. Mô hình có thể có hàng triệu trọng số.

**Gradient descent thường (vanilla):** `w = w − lr × gradient`. Thuật toán chỉ có một dòng này.

**Learning rate là siêu tham số quan trọng nhất:**
- Quá lớn (ví dụ 1.0): vọt qua đáy, nảy qua lại giữa hai vách, rồi phân kỳ.
- Quá nhỏ (ví dụ 0.0001): hàng nghìn bước mới tới.
- Không có công thức tính sẵn, phải thử. Điểm xuất phát thường dùng: **0.001 cho Adam**, **0.01 cho SGD có momentum**.

**Batch, SGD và mini-batch:** khác nhau ở chỗ tính gradient trên bao nhiêu dữ liệu trước mỗi bước.

| Kiểu | Dữ liệu mỗi bước | Đặc điểm |
|---|---|---|
| Batch GD | Toàn bộ dữ liệu | Chính xác nhưng chậm |
| SGD | 1 mẫu | Nhanh nhưng rất nhiễu |
| Mini-batch | 32 đến 256 mẫu | Cân bằng. **Đây là cách mọi người thực sự dùng** |

Nhiễu không phải lỗi: nó giúp thoát khỏi các hố nông và điểm yên ngựa.

**Momentum, như viên bi lăn** (bạn đã thử ở bài 4):
```
v = β·v + gradient
w = w − lr·v
```
Ở thung lũng hẹp, gradient thường đổi hướng trái phải liên tục (đi zigzag). Momentum cộng dồn hướng cũ, nên các thành phần trái phải triệt tiêu nhau, còn hướng xuống dốc thì cộng dồn lại. `β = 0.9` là giữ 90% vận tốc cũ.

**Adam: mỗi trọng số có learning rate riêng.** Adam theo dõi hai đại lượng cho từng trọng số:
- `m`: trung bình động của gradient, giống momentum.
- `v`: trung bình động của **bình phương** gradient, tức gradient thường lớn cỡ nào.

Rồi cập nhật: `w = w − lr × m̂ / (√v̂ + ε)`. Phép chia cho `√v̂` là chìa khoá:
- Trọng số luôn có gradient lớn thì chia cho số lớn, nên bước nhỏ lại.
- Trọng số có gradient nhỏ thì chia cho số nhỏ, nên bước to ra.

**Bias correction** (`m̂ = m / (1 − β₁ᵗ)`): `m` và `v` bắt đầu từ 0 nên vài bước đầu bị kéo về 0. Phép chia này bù lại. Giá trị mặc định `lr=0.001, β₁=0.9, β₂=0.999, ε=1e-8` dùng tốt cho hầu hết bài toán.

**Lịch learning rate:** đầu bước lớn để đi nhanh, cuối bước nhỏ để tinh chỉnh gần đáy.
- Step decay: cứ N epoch thì nhân lr với một hệ số.
- Exponential decay: `lr = lr₀ × decayᵗ`.
- Cosine annealing: giảm theo đường cong cosin, hay dùng cho transformer.
- Warmup: tăng dần lúc đầu rồi mới giảm, giúp mô hình lớn không bất ổn khi mới bắt đầu.

**Lồi và không lồi:**
- Hàm **lồi** (như `x²`) chỉ có một đáy, gradient descent chắc chắn tìm được.
- Loss của mạng nơ-ron **không lồi**: nhiều hố, điểm yên ngựa và vùng phẳng.
- Trong không gian nhiều chiều, hố cục bộ ít khi là vấn đề lớn, vì đa số hố có loss gần bằng đáy tốt nhất. Trở ngại thật là **điểm yên ngựa**: phẳng theo vài hướng nên mô hình đứng yên. Momentum và nhiễu của mini-batch giúp thoát ra.
- Đáy **nhọn** thường tổng quát kém, đáy **phẳng** tổng quát tốt. Đó là một lý do SGD có momentum đôi khi cho độ chính xác cuối cùng tốt hơn Adam.

**Quy tắc thực hành:**
- Bắt đầu bằng Adam với lr=0.001.
- Cần độ chính xác cuối cùng tốt nhất thì thử SGD + momentum (lr=0.01, 0.9).
- Transformer thì dùng AdamW.
- Huấn luyện không ổn định thì giảm lr. Quá chậm thì tăng lr.

## 2. Code: gõ vào `lessons/01-math-foundations/08-optimization/code/optimizers.py`

Ta so ba optimizer trên **hàm Rosenbrock**, một bài kiểm tra kinh điển. Đáy của nó ở `(1, 1)`, nằm trong một thung lũng cong và hẹp: dễ rơi vào thung lũng nhưng khó đi dọc theo nó.

### Bước 1: hàm cần tối ưu và gradient
```python
def rosenbrock(params):
    x, y = params
    return (1 - x) ** 2 + 100 * (y - x ** 2) ** 2

def rosenbrock_gradient(params):
    x, y = params
    df_dx = -2 * (1 - x) + 200 * (y - x ** 2) * (-2 * x)
    df_dy = 200 * (y - x ** 2)
    return [df_dx, df_dy]
```
Giải thích: `f(x,y) = (1−x)² + 100(y−x²)²`. Gradient được tính tay bằng quy tắc chuỗi. Ví dụ phần `100(y−x²)²` đạo hàm theo x là `200(y−x²)·(−2x)`.

### Bước 2: gradient descent thường
```python
class GradientDescent:
    def __init__(self, lr=0.001):
        self.lr = lr

    def step(self, params, grads):
        return [p - self.lr * g for p, g in zip(params, grads)]
```
Giải thích: mỗi optimizer là một **lớp có hàm `step`**. Hàm nhận tham số hiện tại và gradient, trả về tham số mới. Cấu trúc này giống hệt `torch.optim` trong PyTorch.

### Bước 3: SGD có momentum
```python
class SGDMomentum:
    def __init__(self, lr=0.001, momentum=0.9):
        self.lr = lr
        self.momentum = momentum
        self.velocity = None

    def step(self, params, grads):
        if self.velocity is None:
            self.velocity = [0.0] * len(params)
        self.velocity = [
            self.momentum * v + g
            for v, g in zip(self.velocity, grads)
        ]
        return [p - self.lr * v for p, v in zip(params, self.velocity)]
```
Giải thích: `velocity` được **lưu trong đối tượng** giữa các lần gọi `step`. Đó là "trí nhớ" của optimizer. Lần gọi đầu nó còn `None`, nên tạo danh sách toàn số 0 cùng độ dài với `params`.

### Bước 4: Adam
```python
class Adam:
    def __init__(self, lr=0.001, beta1=0.9, beta2=0.999, epsilon=1e-8):
        self.lr = lr
        self.beta1 = beta1
        self.beta2 = beta2
        self.epsilon = epsilon
        self.m = None
        self.v = None
        self.t = 0

    def step(self, params, grads):
        if self.m is None:
            self.m = [0.0] * len(params)
            self.v = [0.0] * len(params)

        self.t += 1

        self.m = [
            self.beta1 * m + (1 - self.beta1) * g
            for m, g in zip(self.m, grads)
        ]
        self.v = [
            self.beta2 * v + (1 - self.beta2) * g ** 2
            for v, g in zip(self.v, grads)
        ]

        m_hat = [m / (1 - self.beta1 ** self.t) for m in self.m]
        v_hat = [v / (1 - self.beta2 ** self.t) for v in self.v]

        return [
            p - self.lr * mh / (vh ** 0.5 + self.epsilon)
            for p, mh, vh in zip(params, m_hat, v_hat)
        ]
```
Giải thích:
- `t` đếm số bước, dùng cho bias correction.
- `m` là trung bình động của gradient, `v` là trung bình động của `g²`.
- `vh ** 0.5` là căn bậc hai. `epsilon` rất nhỏ, để không bao giờ chia cho 0.
- `zip` có thể ghép **ba** danh sách cùng lúc: `params`, `m_hat`, `v_hat`.

### Bước 5: chạy và so sánh
```python
def optimize(optimizer, func, grad_func, start, steps=5000):
    params = list(start)
    history = [params[:]]
    for _ in range(steps):
        grads = grad_func(params)
        params = optimizer.step(params, grads)
        history.append(params[:])
    return history

start = [-1.0, 1.0]

gd_history = optimize(GradientDescent(lr=0.0005), rosenbrock, rosenbrock_gradient, start)
sgd_history = optimize(SGDMomentum(lr=0.0001, momentum=0.9), rosenbrock, rosenbrock_gradient, start)
adam_history = optimize(Adam(lr=0.01), rosenbrock, rosenbrock_gradient, start)

for name, history in [("GD", gd_history), ("SGD+M", sgd_history), ("Adam", adam_history)]:
    final = history[-1]
    loss = rosenbrock(final)
    print(f"{name:6s} -> x={final[0]:.6f}, y={final[1]:.6f}, loss={loss:.8f}")
```
Giải thích:
- `optimize` là vòng huấn luyện chung cho **mọi** optimizer, vì chúng đều có cùng hàm `step`.
- `params[:]` tạo bản sao. Nếu không sao chép, mọi phần tử của `history` sẽ trỏ cùng một danh sách.
- `history[-1]` là phần tử cuối cùng.
- `_` trong `for _ in range(...)` nghĩa là biến đếm không dùng tới.

## 3. Kết quả đúng (mình đã chạy thử)
```
GD     -> x=0.798131, y=0.636104, loss=0.04083385
SGD+M  -> x=0.940412, y=0.884127, loss=0.00355685
Adam   -> x=0.999992, y=0.999984, loss=0.00000000
```
Cùng 5000 bước: GD vẫn đang bò dọc thung lũng, momentum tới gần hơn, còn Adam gần như chạm đúng đáy `(1, 1)`.

Gõ xong, bạn lưu file (Ctrl+S) rồi báo mình để kiểm tra.

## Người học

tôi gõ xong rồi, kiểm tra giúp tôi

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #15)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: amsbgB2_ — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="amsbgB2_" kind="repl-eval" at="2026-12-08T16:23:02.179Z" eval="15" ms="218" status="settled">
> <result>-rw-rw-r-- 1 neuro neuro 2629 23:21:25 ~/Documents/AI/ai-learning/lessons/01-math-foundations/08-optimization/code/optimizers.py
> Traceback (most recent call last):
>   File "~/Documents… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 1
> -rw-rw-r-- 1 neuro neuro 2629 23:21:25 ~/Documents/AI/ai-learning/lessons/01-math-foundations/08-optimization/code/optimizers.py
> Traceback (most recent call last):
>   File "~/Documents/AI/ai-learning/lessons/01-math-foundations/08-optimization/code/optimizers.py", line 81, in <module>
>     adam_history = optimize(Adam(lr=0.01), rosenbrock, rosenbrock_gradient, start)
>                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
>   File "~/Documents/AI/ai-learning/le… [đã cắt]

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #16)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: YD0C-2H6 — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="YD0C-2H6" kind="repl-eval" at="2026-12-08T16:23:04.115Z" eval="16" ms="118" status="settled">
> <result>
>     def step(self, params, grads):
>         if self.velocity is None:
>             self.velocity = [0.0] * len(params)
>         self.velocity = [self.momentum * v + g for v, g in zip(se… [đã cắt]

## Gia sư

*[công cụ: Read]*

## Người học

>

## Gia sư

Code của bạn **bị lỗi khi chạy Adam**. GD và SGD+M không có lỗi. Chương trình dừng ở Adam với thông báo:

```
OverflowError: (34, 'Numerical result out of range')
```
Lỗi này nghĩa là có một số lớn tới mức vượt giới hạn số thực của máy tính.

**Nguyên nhân:** trong `Adam.step`, khi cập nhật `self.m`, bạn gõ nhầm `v` thay cho `m`:

```python
        self.m = [
            self.beta1 * v + (1 - self.beta1) * g
            for v, g in zip(self.v, grads)        # sai: dùng self.v
        ]
```

Sửa thành:

```python
        self.m = [
            self.beta1 * m + (1 - self.beta1) * g
            for m, g in zip(self.m, grads)
        ]
```

**Vì sao chỉ nhầm một chữ mà số lại nổ tung:** `m` phải là trung bình của **gradient** (có thể âm hoặc dương). Code sai lại lấy `v`, trung bình của **gradient bình phương** (luôn dương và rất lớn), làm `m`. Khi đó Adam luôn bước theo một hướng sai và rất mạnh. Tham số bay ra xa, gradient của Rosenbrock tăng theo lũy thừa bậc 3, rồi `g ** 2` vượt giới hạn của số thực.

Đây là kiểu lỗi bạn đã gặp ở bài 2: ghép nhầm tên biến giữa hai khối code giống nhau. Khi gõ hai đoạn trông giống nhau, hãy kiểm tra lại từng tên biến.

Sửa xong, bạn lưu lại và báo mình. Kết quả đúng phải là:
```
GD     -> x=0.798131, y=0.636104, loss=0.04083385
SGD+M  -> x=0.940412, y=0.884127, loss=0.00355685
Adam   -> x=0.999992, y=0.999984, loss=0.00000000
```

## Người học

tôi sửa xong rồi, kiểm tra lại giúp tôi

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #17)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: VnwEtGIz — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="VnwEtGIz" kind="repl-eval" at="2026-12-08T16:23:46.071Z" eval="17" ms="216" status="settled">
> <result>-rw-rw-r-- 1 neuro neuro 2629 23:23:33 ~/Documents/AI/ai-learning/lessons/01-math-foundations/08-optimization/code/optimizers.py
> GD     --&gt; x=0.798131, y=0.636104, loss=0.04083385
> … [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 1
> -rw-rw-r-- 1 neuro neuro 2629 23:23:33 ~/Documents/AI/ai-learning/lessons/01-math-foundations/08-optimization/code/optimizers.py
> GD     --> x=0.798131, y=0.636104, loss=0.04083385
> SGD+M  --> x=0.940412, y=0.884127, loss=0.00355685
> Adam   --> x=0.999992, y=0.999984, loss=0.00000000
> 1,3c1,3
> < GD     --> x=0.798131, y=0.636104, loss=0.04083385
> < SGD+M  --> x=0.940412, y=0.884127, loss=0.00355685
> < Adam   --> x=0.999992, y=0.999984, loss=0.00000000
> ---
> > GD     -> x=0.798131, y=0.636104,… [đã cắt]

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #18)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: KQezXaqU — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="KQezXaqU" kind="repl-eval" at="2026-12-08T16:23:51.763Z" eval="18" ms="2152" status="settled">
> <result>ok 2 files changed, 91 insertions(+), 1 deletion(-)
> ok
> ok</result>
> </event>

## Gia sư

*[công cụ: Read]*

## Người học

>

## Gia sư

*[công cụ: Write]*

## Người học

>

## Gia sư

*[công cụ: Bash]*

## Người học

>

## Gia sư

Code giờ **chạy đúng**, mình đã commit và push lên GitHub. Cả ba số khớp từng chữ số với bản mẫu:

```
GD     --> x=0.798131, y=0.636104, loss=0.04083385
SGD+M  --> x=0.940412, y=0.884127, loss=0.00355685
Adam   --> x=0.999992, y=0.999984, loss=0.00000000
```
Khác biệt duy nhất là bạn in mũi tên `-->` thay cho `->`, chỉ ảnh hưởng hiển thị.

**Bài tập của bài 8:**
1. **Quét learning rate:** chạy GD với lr 0.0001, 0.0005, 0.001, 0.005 và 0.01, tìm lr lớn nhất mà vẫn hội tụ.
2. **So momentum:** thử 0.0, 0.5, 0.9 và 0.99, xem giá trị nào nhanh nhất, giá trị nào vọt quá đáy.
3. **Thoát điểm yên ngựa:** chạy cả ba optimizer trên `f = x² − y²` từ `(0.01, 0.01)`, xem optimizer nào thoát ra được.
4. **Giảm learning rate dần:** thêm `lr = lr₀ × 0.999^step` vào GD, so với khi không giảm.

Bạn muốn:
- **(a) Xem lời giải** rồi gõ lại, hoặc
- **(b) Bỏ qua** và đóng bài 8 để sang bài 9 (Lý thuyết thông tin)?

## Người học

b, luu tien do va push len github

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #19)

## Gia sư

*[công cụ: Poll]*
