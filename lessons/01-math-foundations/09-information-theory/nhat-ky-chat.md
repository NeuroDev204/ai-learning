## Gia sư

Đã pull về 6 commit mới. Bạn đã học xong **Bài 7 (Bayes)** và **Bài 8 (Tối ưu hóa)** trên máy khác. `upstream` vẫn ở đúng commit đã ghim.

**Bài hiện tại: Bài 9, Lý thuyết thông tin (Information Theory)**, loại Learn, khoảng 60 phút. Mình đã tạo thư mục `lessons/01-math-foundations/09-information-theory/`.

**Mục tiêu (4 việc):**
1. Tự tính entropy, cross-entropy và độ phân kỳ KL (KL divergence), và thấy chúng liên hệ với nhau thế nào.
2. Hiểu vì sao làm loss cross-entropy nhỏ nhất cũng chính là làm likelihood lớn nhất.
3. Dùng thông tin tương hỗ (mutual information) để xếp hạng mức hữu ích của các đặc trưng (feature).
4. Hiểu perplexity, con số hay gặp khi đánh giá mô hình ngôn ngữ.

**Vì sao cần học?** Bạn đã viết `cross_entropy_loss` ở Bài 6. Trong các bài báo về AI, bạn sẽ gặp liên tục "perplexity", "KL divergence" (trong VAE, distillation, RLHF). Thực ra **đều là một ý tưởng, chỉ khoác các tên khác nhau**.

---

**Phần 1 trên 5: Độ bất ngờ (surprise) và entropy**

**Ví dụ đời thường:** hai bản tin.
- "Sáng nay mặt trời mọc." Chẳng ai ngạc nhiên, nên tin này mang **0 thông tin**.
- "Bạn trúng xổ số." Rất bất ngờ, nên tin này mang **nhiều thông tin**.

Sự kiện càng hiếm thì khi xảy ra càng mang nhiều thông tin.

**Độ bất ngờ (information content):**
```
I(x) = −log₂ p(x)      (đơn vị: bit)
```

| Sự kiện | Xác suất | Độ bất ngờ |
|---|---|---|
| Chắc chắn xảy ra | 1.0 | 0 bit |
| Đồng xu ra ngửa | 0.5 | 1 bit |
| Xúc xắc ra 6 | 0.167 | 2.58 bit |
| Cơ hội 1 phần 1000 | 0.001 | 9.97 bit |

**Vì sao lại dùng log?**
- p = 1 thì log bằng 0, nên sự kiện chắc chắn có độ bất ngờ bằng 0.
- p càng nhỏ thì −log càng lớn.
- Hai sự kiện độc lập có xác suất **nhân** với nhau, còn độ bất ngờ thì **cộng** lại, vì log biến phép nhân thành phép cộng (Bài 6).

Log cơ số 2 cho đơn vị **bit**. Log tự nhiên (`math.log`) cho đơn vị **nat**. Cùng một ý, chỉ khác đơn vị, giống mét và feet.

**Entropy, ký hiệu H(P):** **độ bất ngờ trung bình**, tức kỳ vọng (Bài 6) của độ bất ngờ trên mọi kết quả có thể xảy ra.
```
H(P) = −Σ p(x) · log₂ p(x)
```

**Ví dụ:**
- **Đồng xu cân:** H = −(0.5·log₂0.5 + 0.5·log₂0.5) = **1 bit**. Không đoán trước được gì, nên mức không chắc chắn là tối đa.
- **Đồng xu lệch, 99% ngửa:** H ≈ **0.08 bit**. Gần như biết trước sẽ ra ngửa, nên mỗi lần tung gần như không cho thêm thông tin.

**Ý nghĩa:** entropy đo mức **không chắc chắn vốn có** của một phân phối. Đó cũng là giới hạn nén dữ liệu: không có cách nén nào làm mỗi ký tự trung bình tốn ít hơn H bit.

**Liên hệ AI:** mô hình phân loại cho ra `[0.33, 0.33, 0.33]` thì entropy cao: mô hình đang phân vân. Cho ra `[0.98, 0.01, 0.01]` thì entropy thấp: mô hình rất tự tin.

**Việc tiếp theo, dưới 2 phút:** nhắn "tiếp" để sang Phần 2: cross-entropy và KL divergence, mối nối giữa entropy và loss bạn đang dùng.

## Người học

tiếp

## Gia sư

*[công cụ: Bash]*

## Người học

> ```
> 
> Properties:
> - $I(X;Y) \ge 0$ always. You never lose information by observing something.
> - $I(X;Y) = 0$ if and only if $X$ and $Y$ are independent.
> - $I(X;Y) = I(Y;X)$. It is symmetric, unlike KL divergence.
> - $I(X;X) = H(X)$. A variable shares all its information with itself.
> 
> **Mutual information for feature selection.** In ML, you want features that are informative about the target. Mutual information gives you a principled way to rank features:
> 
> 1. For each feature $X_i$, compute $I(X_i;… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Do bat ngo khi tung ra 6: 2.5850 bits
> Fair coin entropy:   1.0000 bits
> Biased coin entropy: 0.0808 bits
> Fair die entropy:    2.5850 bits
> 
> Entropy of true dist: 1.1568 bits
> CE (good model):      1.1896 bits
> CE (bad model):       3.0219 bits
> KL (good):            0.0328 bits
> KL (bad):             1.8651 bits
> KL(P||Q) = 1.8651, KL(Q||P) = 2.0193

## Gia sư

**Phần 2 trên 5: Cross-entropy và KL divergence**

**Ví dụ đời thường:** bạn đi du lịch Đà Lạt nhưng soạn đồ theo kiểu đi Sài Gòn. Thời tiết thật (phân phối **P**) là lạnh, nhưng bạn chuẩn bị theo dự đoán (phân phối **Q**) là nóng. Cứ mỗi lần trời lạnh, bạn lại "bất ngờ" hơn mức đáng phải bất ngờ.

**Cross-entropy H(P, Q):** độ bất ngờ trung bình khi sự việc thật diễn ra theo **P**, nhưng bạn dự đoán theo **Q**.
```
H(P, Q) = −Σ p(x) · log q(x)
```
- **Q khớp hoàn toàn với P:** cross-entropy bằng đúng entropy H(P), mức bất ngờ tối thiểu không thể tránh.
- **Q lệch khỏi P:** cross-entropy **lớn hơn** H(P).

**Liên hệ với loss của bạn:** trong bài toán phân loại, P là one-hot, ví dụ `[1, 0, 0]` khi đáp án là lớp 0. Mọi số hạng có p = 0 biến mất, chỉ còn:
```
H(P, Q) = −log q(lớp đúng)
```
Đây đúng là hàm `cross_entropy_loss` bạn đã viết ở Bài 6.

**KL divergence D_KL(P ‖ Q):** **phần bất ngờ thừa** do dùng Q thay vì P.
```
D_KL(P ‖ Q) = H(P, Q) − H(P)
    cross-entropy  =  entropy  +  KL
```
- KL luôn ≥ 0. KL bằng 0 khi và chỉ khi Q = P.
- Trong lúc huấn luyện, H(P) của dữ liệu thật **không đổi**. Vì vậy **giảm cross-entropy cũng chính là giảm KL**, tức là kéo dự đoán của mô hình về gần phân phối thật.
- **KL không đối xứng:** D_KL(P‖Q) ≠ D_KL(Q‖P), nên nó không phải một "khoảng cách" thật sự. Hãy nghĩ tới việc soạn đồ đi Đà Lạt rồi gặp nắng nóng, và soạn đồ đi Sài Gòn rồi gặp lạnh: mức "khổ" hai trường hợp không bằng nhau.

**Liên hệ AI:**
- **VAE** (một loại mô hình sinh ảnh): dùng KL để giữ không gian ẩn gần với phân phối chuẩn.
- **Distillation** (mô hình nhỏ học theo mô hình lớn): giảm KL giữa dự đoán của hai mô hình.
- **RLHF** (cách huấn luyện ChatGPT theo phản hồi người dùng): dùng KL để không cho mô hình mới đi quá xa mô hình gốc.

---

Tạo file `lessons/01-math-foundations/09-information-theory/code/information_theory.py`:

```python
import math


def information_content(p, base=2):
    if p <= 0 or p > 1:
        return float('inf') if p <= 0 else 0.0
    return -math.log(p) / math.log(base)


def entropy(probs, base=2):
    return sum(p * information_content(p, base) for p in probs if p > 0)


def cross_entropy(p, q, base=2):
    total = 0.0
    for pi, qi in zip(p, q):
        if pi > 0:
            if qi <= 0:
                return float('inf')
            total += pi * (-math.log(qi) / math.log(base))
    return total


def kl_divergence(p, q, base=2):
    return cross_entropy(p, q, base) - entropy(p, base)


if __name__ == "__main__":
    print(f"Do bat ngo khi tung ra 6: {information_content(1/6):.4f} bits")
    print(f"Fair coin entropy:   {entropy([0.5, 0.5]):.4f} bits")
    print(f"Biased coin entropy: {entropy([0.99, 0.01]):.4f} bits")
    print(f"Fair die entropy:    {entropy([1/6] * 6):.4f} bits")

    true_dist = [0.7, 0.2, 0.1]
    good_model = [0.6, 0.25, 0.15]
    bad_model = [0.1, 0.1, 0.8]
    print(f"\nEntropy of true dist: {entropy(true_dist):.4f} bits")
    print(f"CE (good model):      {cross_entropy(true_dist, good_model):.4f} bits")
    print(f"CE (bad model):       {cross_entropy(true_dist, bad_model):.4f} bits")
    print(f"KL (good):            {kl_divergence(true_dist, good_model):.4f} bits")
    print(f"KL (bad):             {kl_divergence(true_dist, bad_model):.4f} bits")
    print(f"KL(P||Q) = {kl_divergence(true_dist, bad_model):.4f}, KL(Q||P) = {kl_divergence(bad_model, true_dist):.4f}")
```

**Giải thích:**
- `-math.log(p) / math.log(base)` là công thức **đổi cơ số log**: log₂ p = ln p / ln 2.
- `information_content` xử lý hai trường hợp biên:
  - p ≤ 0: trả về vô cùng (`inf`), vì sự kiện không thể xảy ra mà lại xảy ra thì bất ngờ vô hạn.
  - p > 1: trả về 0. Đây là xác suất không hợp lệ; bản gốc chọn cách xử lý này.
- `entropy` bỏ qua các p = 0 (`if p > 0`), vì quy ước 0·log 0 = 0. Kết hợp với định nghĩa ở Phần 1, đây chính là `Σ p · độ bất ngờ`.
- `cross_entropy`: nếu P nói "có thể xảy ra" (pi > 0) mà Q nói "không thể" (qi = 0), thì loss là vô cùng. Đây là lý do mô hình **không bao giờ** được gán xác suất 0 tuyệt đối.
- `kl_divergence` dùng thẳng đẳng thức **KL = cross-entropy − entropy**.

**Kết quả mong đợi** (mình đã chạy thử):
```
Do bat ngo khi tung ra 6: 2.5850 bits
Fair coin entropy:   1.0000 bits
Biased coin entropy: 0.0808 bits
Fair die entropy:    2.5850 bits

Entropy of true dist: 1.1568 bits
CE (good model):      1.1896 bits
CE (bad model):       3.0219 bits
KL (good):            0.0328 bits
KL (bad):             1.8651 bits
KL(P||Q) = 1.8651, KL(Q||P) = 2.0193
```

**Đọc kết quả:**
- Mô hình tốt chỉ lãng phí **0.03 bit** so với mức tối thiểu 1.1568. Mô hình kém lãng phí **1.87 bit**.
- Dòng cuối chứng minh KL không đối xứng: 1.8651 ≠ 2.0193.
- Entropy của xúc xắc cân (2.585 bit) bằng đúng độ bất ngờ khi tung ra 6. Lý do: mọi mặt có cùng xác suất, nên trung bình của độ bất ngờ cũng bằng độ bất ngờ của từng mặt.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 information_theory.py` trong thư mục `code/`, rồi nhắn "xong".

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 2
> infomation_theory.py
> python3: can't open file '~/Documents/AI/ai-learning/lessons/01-math-foundations/09-information-theory/code/information_theory.py': [Errno 2] No such file or directory

## Gia sư

*[công cụ: Bash]*

## Người học

> Do bat ngo khi tung ra 6: 2.5850 bits
> Fair coin entropy:   1.0000 bits
> Biased coin entropy: 0.0808 bits
> Fair die entropy:    2.5850 bits
> 
> Entropy of true dist: 1.1568 bits
> CE (good model):      1.1896 bits
> CE (bad model):       3.0219 bits
> KL (good):            0.0328 bits
> KL (bad):             1.8651 bits
> KL(P||Q) = 1.8651, KL(Q||P) = 2.0193

## Gia sư

*[công cụ: Bash]*

## Người học

> Softmax:    [0.659, 0.2424, 0.0986]
> Loss:       0.4170 nats
> Perplexity: 1.52
> 
> Doan bua 3 lop -> perplexity: 3.00
> Tu tin dung   -> perplexity: 1.0001
> 
> Cross-entropy loss:      1.400910
> Negative log-likelihood: 1.400910
> Difference:              0.00e+00

## Gia sư

Code chạy đúng, cả 11 dòng khớp kết quả mong đợi. **Phần 2 trên 5 xong.**

Có một lỗi chính tả nhỏ: tên file là `infomation_theory.py`, thiếu chữ **r**. Nên đổi lại cho đúng, để sau này tìm file hoặc `import` không bị nhầm. Chạy lệnh này trong thư mục `code/`:
```
mv infomation_theory.py information_theory.py
```

---

**Phần 3 trên 5: Perplexity, và vì sao cross-entropy cũng là NLL**

**1. Perplexity: mô hình đang "phân vân giữa bao nhiêu lựa chọn"**
```
perplexity = e^(loss)       (loss tính bằng nat)
```

**Ví dụ đời thường:** một học sinh làm bài trắc nghiệm.
- Học sinh đoán bừa giữa 3 đáp án thì perplexity = **3**.
- Học sinh biết chắc đáp án thì perplexity = **1**.

Perplexity là "số lựa chọn hiệu dụng" mà mô hình còn phân vân.

**Liên hệ AI:** một mô hình ngôn ngữ có perplexity bằng 20 nghĩa là, trung bình, ở mỗi từ nó phân vân như thể đang chọn giữa 20 từ có khả năng ngang nhau, dù từ điển có tới 50.000 từ. Perplexity càng thấp thì mô hình càng tốt.

**2. Cross-entropy = Negative Log-Likelihood (NLL)**
- **Likelihood:** xác suất mô hình gán cho **toàn bộ** các đáp án đúng trong dữ liệu, bằng tích các xác suất từng mẫu.
- **Huấn luyện tốt** là làm likelihood lớn nhất. Bài 7 gọi việc này là MLE.
- Lấy −log (Bài 6) thì tích thành tổng, và "lớn nhất" thành "nhỏ nhất". Tổng đó chính là **tổng cross-entropy** của các mẫu.

Vậy ba cách nhìn sau là **cùng một việc**:
- giảm cross-entropy (lý thuyết thông tin),
- giảm KL tới phân phối thật (Phần 2),
- tăng likelihood, tức MLE (thống kê).

---

Tạo file `code/ce_loss.py`:

```python
import math
import random


def softmax(logits):
    max_logit = max(logits)
    exps = [math.exp(z - max_logit) for z in logits]
    total = sum(exps)
    return [e / total for e in exps]


def cross_entropy_loss(true_class, logits):
    probs = softmax(logits)
    return -math.log(probs[true_class])


logits = [2.0, 1.0, 0.1]
loss = cross_entropy_loss(0, logits)
print(f"Softmax:    {[round(p, 4) for p in softmax(logits)]}")
print(f"Loss:       {loss:.4f} nats")
print(f"Perplexity: {math.exp(loss):.2f}")

print(f"\nDoan bua 3 lop -> perplexity: {math.exp(cross_entropy_loss(0, [0.0, 0.0, 0.0])):.2f}")
print(f"Tu tin dung   -> perplexity: {math.exp(cross_entropy_loss(0, [10.0, 0.0, 0.0])):.4f}")

random.seed(42)
n_samples, n_classes = 1000, 3
true_labels = [random.randint(0, n_classes - 1) for _ in range(n_samples)]
model_logits = [[random.gauss(0, 1) for _ in range(n_classes)] for _ in range(n_samples)]

ce_loss = sum(cross_entropy_loss(y, z) for y, z in zip(true_labels, model_logits)) / n_samples
nll = -sum(math.log(softmax(z)[y]) for y, z in zip(true_labels, model_logits)) / n_samples
print(f"\nCross-entropy loss:      {ce_loss:.6f}")
print(f"Negative log-likelihood: {nll:.6f}")
print(f"Difference:              {abs(ce_loss - nll):.2e}")
```

**Giải thích:**
- `softmax` ở đây gọn hơn bản ở Bài 6: trừ max ngay bên trong `exp(z - max_logit)`.
- Logits `[0, 0, 0]` cho xác suất đều 1/3, nên loss = ln 3, và perplexity = e^(ln 3) = **3**. Đúng như đoán bừa giữa 3 lựa chọn.
- `random.gauss(0, 1)` rút một số ngẫu nhiên theo phân phối chuẩn, tâm 0, độ rộng 1. Đoạn này giả lập một mô hình đoán ngẫu nhiên trên 1000 mẫu.
- `ce_loss` và `nll` tính theo **hai công thức khác nhau** nhưng ra **cùng một số**. Đó là phần chứng minh bằng code cho ý số 2.

**Kết quả mong đợi** (mình đã chạy thử):
```
Softmax:    [0.659, 0.2424, 0.0986]
Loss:       0.4170 nats
Perplexity: 1.52

Doan bua 3 lop -> perplexity: 3.00
Tu tin dung   -> perplexity: 1.0001

Cross-entropy loss:      1.400910
Negative log-likelihood: 1.400910
Difference:              0.00e+00
```

Mô hình đoán ngẫu nhiên có loss khoảng 1.40, cao hơn mức đoán bừa đều là ln 3 ≈ 1.10. Lý do: logits ngẫu nhiên đôi khi làm mô hình **tự tin vào đáp án sai**, và cross-entropy phạt nặng những lần đó.

**Việc tiếp theo, dưới 2 phút:** đổi tên file bằng lệnh `mv` ở trên. Sau đó gõ `ce_loss.py`, chạy, rồi nhắn "xong".

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> ce_loss.py
> infomation_theory.py
> Softmax: [0.659, 0.2424, 0.0986]
> Loss: 0.4170 nats
> Perplexity: 1.52
> 
> Doan bua 3 lop -> perplexity: 3.00
> Tu tin dung -> perplexity: 1.0001
> 
> Cross-entropy loss: 1.400910
> Negative log-likelihood: 1.400910
> Difference: 0.00e+00

## Gia sư

*[công cụ: Bash]*

## Người học

> MI (doc lap):        0.0000 bits
> MI (lien quan):      0.5310 bits
> MI (giong het nhau): 1.0000 bits
> MI (thoi tiet, mang o): 0.3973 bits

## Gia sư

`ce_loss.py` chạy đúng: cross-entropy và NLL ra cùng `1.400910`, chênh lệch bằng 0. **Phần 3 trên 5 xong.**

Thư mục `code/` vẫn còn file `infomation_theory.py` (thiếu chữ r). Bạn có thể bỏ qua, nhưng nên đổi lại tên cho đúng: `mv infomation_theory.py information_theory.py`.

---

**Phần 4 trên 5: Thông tin tương hỗ (mutual information, MI)**

**Câu hỏi:** biết X thì đoán Y tốt hơn được bao nhiêu?

**Ví dụ đời thường:** nhìn thấy trời mưa (X), bạn đoán được ngay người đi đường có mang ô (Y) hay không. Hai thứ này có **nhiều** thông tin chung. Còn màu áo của bạn hôm nay thì chẳng giúp gì cho việc đoán ô, nên thông tin chung bằng **0**.

```
I(X; Y) = H(X) − H(X | Y)
        = độ bất định ban đầu về X − độ bất định về X còn lại sau khi biết Y
```

**Bảng xác suất đồng thời (joint):** mỗi ô là P(X = hàng, Y = cột). Ví dụ:

|  | Không mang ô | Mang ô | Tổng hàng = P(X) |
|---|---|---|---|
| Nắng | 0.40 | 0.10 | 0.50 |
| Mưa | 0.05 | 0.45 | 0.50 |
| **Tổng cột = P(Y)** | 0.45 | 0.55 | 1 |

Tổng theo hàng và tổng theo cột gọi là **phân phối biên (marginal)**.

**Công thức:**
```
I(X; Y) = Σ p(x,y) · log( p(x,y) / (p(x)·p(y)) )
```
Nếu X và Y độc lập thì p(x,y) = p(x)·p(y) (Bài 6). Khi đó log 1 = 0, nên MI = 0.

**Tính chất:**
- MI luôn ≥ 0.
- MI = 0 khi và chỉ khi X và Y **độc lập**.
- MI **đối xứng**: I(X;Y) = I(Y;X). Khác với KL ở Phần 2.

**Liên hệ AI, chọn đặc trưng (feature selection):** tính MI giữa từng đặc trưng và nhãn cần dự đoán, rồi giữ các đặc trưng có MI cao. MI bắt được **mọi kiểu liên hệ**, kể cả liên hệ không phải đường thẳng, trong khi hệ số tương quan Pearson chỉ bắt được liên hệ tuyến tính.

**Cây quyết định (decision tree)** cũng dùng đúng ý này: mỗi lần chia nhánh, nó chọn đặc trưng làm **giảm entropy của nhãn nhiều nhất**.

---

Tạo file `code/mutual_info.py`:

```python
import math


def mutual_information(joint_probs, base=2):
    rows = len(joint_probs)
    cols = len(joint_probs[0])

    margin_x = [sum(joint_probs[i][j] for j in range(cols)) for i in range(rows)]
    margin_y = [sum(joint_probs[i][j] for i in range(rows)) for j in range(cols)]

    mi = 0.0
    for i in range(rows):
        for j in range(cols):
            pxy = joint_probs[i][j]
            if pxy > 0:
                mi += pxy * math.log(pxy / (margin_x[i] * margin_y[j])) / math.log(base)
    return mi


independent = [[0.25, 0.25], [0.25, 0.25]]
dependent = [[0.45, 0.05], [0.05, 0.45]]
identical = [[0.5, 0.0], [0.0, 0.5]]

print(f"MI (doc lap):        {mutual_information(independent):.4f} bits")
print(f"MI (lien quan):      {mutual_information(dependent):.4f} bits")
print(f"MI (giong het nhau): {mutual_information(identical):.4f} bits")

# hang: troi nang / mua; cot: khong mang o / mang o
thoi_tiet_o = [[0.40, 0.10], [0.05, 0.45]]
print(f"MI (thoi tiet, mang o): {mutual_information(thoi_tiet_o):.4f} bits")
```

**Giải thích:**
- `margin_x`: cộng theo **hàng**, ra P(X). `margin_y`: cộng theo **cột**, ra P(Y).
- Hai vòng `for` lồng nhau đi qua từng ô của bảng và cộng số hạng của công thức. Ô có xác suất bằng 0 thì bỏ qua, vì 0·log 0 = 0.
- `identical`: X luôn bằng Y. Biết X là biết **hoàn toàn** Y, nên MI = H(X) = 1 bit, bằng entropy của một đồng xu cân.

**Kết quả mong đợi** (mình đã chạy thử):
```
MI (doc lap):        0.0000 bits
MI (lien quan):      0.5310 bits
MI (giong het nhau): 1.0000 bits
MI (thoi tiet, mang o): 0.3973 bits
```

**Đọc kết quả:** MI tăng dần theo mức liên hệ. Độc lập cho 0, liên quan nhiều cho khoảng 0.5, giống hệt nhau cho 1 bit (mức tối đa, vì X chỉ có 1 bit thông tin). Thời tiết và chuyện mang ô chia sẻ khoảng 0.4 bit.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 mutual_info.py`, rồi nhắn "xong".

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> ce_loss.py
> infomation_theory.py
> mutual_info.py
> MI (doc lap):  0.0000 bits
> MI (lien quan): 0.5310 bits
> MI (giong het nhau): 1.0000 bits
> MI (thoi tiet, mang o): 0.3973 bits

## Gia sư

*[công cụ: Bash]*

## Người học

> 065d51c wip: 01-math-foundations/09 code

## Gia sư

`mutual_info.py` chạy đúng cả 4 dòng. Mình đã lưu vào git, commit `065d51c`. **Phần 4 trên 5 xong.**

---

**Phần 5 trên 5: Làm mượt nhãn (label smoothing) và tổng kết**

**Làm mượt nhãn:** thay vì bắt mô hình tin chắc 100% vào nhãn đúng, ta để lại một chút xác suất cho các lớp khác.
```
nhãn mềm = (1 − ε) · nhãn cứng + ε / số_lớp
```
Ví dụ với ε = 0.1 và 4 lớp:
- Nhãn cứng: `[0, 0, 1, 0]`
- Nhãn mềm: `[0.025, 0.025, 0.925, 0.025]`

**Ví dụ đời thường:** giáo viên dạy học sinh rằng "đáp án gần như chắc chắn là C, nhưng đừng tuyệt đối hóa". Học sinh sẽ bớt tự tin thái quá.

**Nhìn bằng lý thuyết thông tin:** nhãn cứng có entropy = 0, không có chút bất định nào. Nhãn mềm có entropy > 0.

**Lợi ích:**
- Muốn khớp nhãn cứng một cách hoàn hảo, logits phải tiến tới vô cùng. Nhãn mềm chặn được điều đó.
- Mô hình không thể tự tin 100%, nên đây cũng là một dạng regularization (Bài 7).
- Xác suất mô hình đưa ra phản ánh độ chắc chắn thật sát hơn, gọi là hiệu chuẩn (calibration) tốt hơn.

---

**Sơ đồ tổng kết toàn bài: mọi thứ là một ý**

```
độ bất ngờ        I(x)    = −log p(x)
entropy           H(P)    = trung bình của độ bất ngờ
cross-entropy     H(P,Q)  = độ bất ngờ khi đoán theo Q, nhưng thực tế diễn ra theo P
KL divergence     KL      = H(P,Q) − H(P), phần bất ngờ lãng phí
loss phân loại            = cross-entropy với nhãn one-hot = −log q(lớp đúng) = NLL
perplexity                = e^loss, số lựa chọn mô hình còn phân vân
mutual information I(X;Y) = H(X) − H(X|Y), lượng thông tin chung
```

Khi loss giảm trong lúc huấn luyện, nghĩa là phân phối mà mô hình dự đoán đang tiến gần tới phân phối thật, đo bằng số nat bị lãng phí.

**Bài tập của bài gốc (5 bài, mình chỉ liệt kê 3 bài đầu):**
1. Entropy của bảng chữ cái tiếng Anh: so trường hợp đều (26 chữ) với tần suất thật.
2. Tính tay cross-entropy cho logits `[5.0, 2.0, 0.5]` khi lớp đúng là 1.
3. Chứng minh KL không đối xứng. Phần 2 đã làm điều này: 1.8651 ≠ 2.0193.

**Việc tiếp theo, dưới 2 phút:** chọn một trong hai:
- **(a)** xem lời giải bài tập;
- **(b)** bỏ qua bài tập, mình ghi chép rồi đóng Bài 9.

## Người học

b
