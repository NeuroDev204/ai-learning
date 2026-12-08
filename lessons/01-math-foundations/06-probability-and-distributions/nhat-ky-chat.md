## Gia sư

**Bài 6: Xác suất và phân phối (Probability and Distributions)**, khoảng 75 phút. Đây là bài loại **Learn**: nặng lý thuyết hơn, ít code hơn các bài trước. Mình đã tạo thư mục `lessons/01-math-foundations/06-probability-and-distributions/`.

**Mục tiêu (4 việc):**
1. Hiểu và tự code các phân phối quen thuộc: Bernoulli, Categorical, Uniform, Normal và Poisson.
2. Tính kỳ vọng (expected value) và phương sai (variance). Hiểu vì sao đường cong hình chuông xuất hiện ở khắp nơi.
3. Viết hàm softmax, hàm biến điểm số của mô hình thành xác suất, kèm mẹo chống tràn số.
4. Tính loss cross-entropy, loại loss mà hầu hết mô hình phân loại dùng.

**Vì sao AI cần xác suất?** Khi một mô hình phân loại ảnh trả lời `[mèo 0.91, chó 0.06, chim 0.03]`, đó là một **phân phối xác suất**. Mô hình ngôn ngữ chọn từ tiếp theo trong 50.000 từ cũng bằng xác suất. Loss đo khoảng cách giữa phân phối mô hình dự đoán và phân phối đúng.

---

**Phần 1 trên 5: Xác suất cơ bản**

**Ví dụ đời thường:** tung một con xúc xắc.
- **Không gian mẫu (sample space):** tập mọi kết quả có thể xảy ra, `{1, 2, 3, 4, 5, 6}`.
- **Biến cố (event):** một nhóm kết quả bạn quan tâm, ví dụ "ra số chẵn" là `{2, 4, 6}`.
- **Xác suất (probability):** số từ 0 (không thể xảy ra) đến 1 (chắc chắn xảy ra). P(chẵn) = 3/6 = 0.5.

**Ba quy tắc nền tảng.** Mọi thứ khác trong xác suất đều suy ra từ ba quy tắc này:
1. Xác suất không bao giờ âm.
2. Tổng xác suất của mọi kết quả bằng 1, vì luôn có một kết quả nào đó xảy ra.
3. Nếu A và B không thể cùng xảy ra, thì P(A hoặc B) = P(A) + P(B).

**Xác suất có điều kiện (conditional probability), viết là `P(A | B)`:** xác suất A xảy ra, **khi đã biết** B xảy ra.
```
P(A | B) = P(A và B) / P(B)
```

**Ví dụ:** rút một lá từ bộ bài 52 lá. Bạn được biết lá đó là lá hình (J, Q hoặc K; có 12 lá như vậy). Xác suất nó là K bằng bao nhiêu?
- Biết lá đó là lá hình, nên ta chỉ xét 12 lá hình. Trong 12 lá đó có 4 lá K.
- Vậy P(K | lá hình) = 4/12 = **1/3**.
- So sánh: nếu không biết gì, P(K) = 4/52 ≈ 0.077. Thông tin "là lá hình" đã thu hẹp phạm vi, làm xác suất tăng lên.

**Độc lập (independent):** biết sự kiện này không cho thêm thông tin gì về sự kiện kia.
- Tung đồng xu hai lần: lần 1 ra mặt ngửa không ảnh hưởng gì tới lần 2. Hai lần tung là độc lập.
- Khi độc lập: `P(A và B) = P(A) × P(B)`. Ví dụ, hai lần đều ngửa có xác suất 0.5 × 0.5 = 0.25.
- Rút bài **không trả lại** thì **không** độc lập: lá đầu đã bị lấy ra, nên lá thứ hai bị ảnh hưởng.

**Liên hệ AI:** mô hình ngôn ngữ tính `P(từ tiếp theo | các từ phía trước)`. Đây chính là xác suất có điều kiện.

**Từ vựng:**

| Thuật ngữ | Nghĩa |
|---|---|
| sample space | tập mọi kết quả có thể |
| event | một nhóm kết quả |
| P(A \| B) | xác suất A khi đã biết B |
| independent | độc lập: biết cái này không giúp đoán cái kia |

**Việc tiếp theo, dưới 2 phút:** nhắn "tiếp" để sang Phần 2: PMF và PDF, hai cách mô tả xác suất cho dữ liệu rời rạc và dữ liệu liên tục.

## Người học

tiep

## Gia sư

*[công cụ: Bash]*

## Người học

> ### Joint and Marginal Distributions
> 
> A joint distribution $P(X, Y)$ describes two random variables together.
> 
> Joint PMF example ($X$ = weather, $Y$ = umbrella):
> 
> | | $Y=0$ (no umbrella) | $Y=1$ (umbrella) | Marginal $P(X)$ |
> |---|---|---|---|
> | $X=0$ (sun) | 0.40 | 0.10 | $P(X=0) = 0.50$ |
> | $X=1$ (rain) | 0.05 | 0.45 | $P(X=1) = 0.50$ |
> | **Marginal $P(Y)$** | $P(Y=0) = 0.45$ | $P(Y=1) = 0.55$ | 1.00 |
> 
> The marginal distribution sums out the other variable:
> 
> ```math
> P(X = x) = \sum_{y} P(X = x… [đã cắt]

## Gia sư

**Phần 2 trên 5: PMF và PDF, cùng 5 phân phối quen thuộc**

**PMF và PDF: hai cách mô tả xác suất**

**Ví dụ đời thường:**
- **Đếm số người trong phòng** là dữ liệu **rời rạc (discrete)**: chỉ có 1, 2, 3 người…, không có 2.7 người.
  Ta dùng **PMF** (probability mass function, hàm khối xác suất). Mỗi giá trị có một xác suất cụ thể, đọc được ngay. Ví dụ với xúc xắc: P(X = 3) = 1/6.
- **Đo chiều cao** là dữ liệu **liên tục (continuous)**: có thể là 170.0, 170.01, 170.0013 cm…
  Ta dùng **PDF** (probability density function, hàm mật độ xác suất). Xác suất cao **đúng** 170.000… cm bằng 0, vì có vô số giá trị. Chỉ có xác suất **trong một khoảng**, ví dụ từ 169 đến 171 cm. Xác suất đó bằng **diện tích dưới đường PDF** trong khoảng ấy.

Lưu ý: giá trị PDF tại một điểm **có thể lớn hơn 1**, vì nó là mật độ chứ không phải xác suất. Chỉ có tổng diện tích dưới đường cong là bắt buộc bằng 1.

**Liên hệ AI:**
- Mô hình phân loại ("mèo, chó hay chim?") cho ra một PMF.
- Các mô hình sinh ảnh dùng PDF, vì làm việc với số liên tục.

---

**5 phân phối quen thuộc:**

| Phân phối | Ví dụ đời thường | Công thức | Dùng trong AI |
|---|---|---|---|
| **Bernoulli** | tung đồng xu 1 lần: có/không | P(1) = p, P(0) = 1 − p | phân loại 2 lớp (thư rác hay không) |
| **Categorical** | tung xúc xắc 1 lần: chọn 1 trong k khả năng | P(i) = pᵢ, tổng các pᵢ = 1 | phân loại nhiều lớp (đầu ra softmax) |
| **Uniform** (đều) | bốc thăm công bằng | rời rạc: 1/n; liên tục trên [a, b]: 1/(b − a) | khởi tạo trọng số ngẫu nhiên |
| **Normal / Gaussian** (chuẩn) | chiều cao người: đa số ở giữa, ít người rất cao hoặc rất thấp | đường cong hình chuông, tham số μ (tâm) và σ (độ rộng) | khởi tạo trọng số, nhiễu |
| **Poisson** | số cuộc gọi tới tổng đài trong 1 giờ | P(k) = λᵏ·e^(−λ) / k!, λ = số trung bình | đếm sự kiện hiếm |

**Quy tắc 68–95–99.7 của phân phối chuẩn:**
- 68% dữ liệu nằm trong khoảng **±1σ** quanh tâm,
- 95% nằm trong khoảng **±2σ**,
- 99.7% nằm trong khoảng **±3σ**.

Ví dụ: chiều cao có μ = 165 cm và σ = 7 cm. Khi đó 95% số người cao từ 151 đến 179 cm.

**Ký hiệu trong công thức Poisson:**
- `k!` (k giai thừa) = 1 × 2 × … × k. Ví dụ 4! = 24.
- `e ≈ 2.718` là hằng số Euler, chính là cơ số của `math.exp` mà bạn đã dùng ở Bài 5.

**Việc tiếp theo, dưới 2 phút:** nhắn "tiếp" để sang Phần 3: kỳ vọng (expected value) và phương sai (variance), rồi gõ code đầu tiên của bài.

## Người học

tiep

## Gia sư

*[công cụ: Bash]*

## Người học

> P(K | la hinh) = 0.3333
> Bernoulli P(1), p=0.7: 0.7
> Categorical P(meo): 0.7
> Poisson P(k=2), lam=3: 0.2240
> Uniform pdf(0.5) tren [0, 2]: 0.5
> Normal pdf(0), mu=0, sigma=1: 0.3989
> Normal pdf(0), mu=0, sigma=0.1: 3.9894  (>1 van hop le)
> Xuc xac: E[X] = 3.5000, Var(X) = 2.9167, SD = 1.7078

## Gia sư

**Phần 3 trên 5: Kỳ vọng, phương sai và code đầu tiên của bài**

**Kỳ vọng (expected value), ký hiệu `E[X]`:** giá trị trung bình nếu bạn lặp lại một việc rất nhiều lần.

**Ví dụ đời thường:** một trò chơi tung xúc xắc, ra số mấy thì được bấy nhiêu nghìn đồng. Chơi 1000 lần thì trung bình mỗi lần bạn được bao nhiêu?
```
E[X] = 1·(1/6) + 2·(1/6) + … + 6·(1/6) = 3.5
```
Công thức chung: **E[X] = tổng của (giá trị × xác suất của giá trị đó)**. Đây là trung bình có trọng số.

Lưu ý: không bao giờ tung ra 3.5. Kỳ vọng là mức trung bình về lâu dài, không phải một kết quả cụ thể.

**Phương sai (variance), ký hiệu `Var(X)`:** đo mức **phân tán** của kết quả quanh kỳ vọng.
```
Var(X) = tổng của xác suất × (giá trị − E[X])²
```
- Bình phương để độ lệch âm không triệt tiêu độ lệch dương.
- **Độ lệch chuẩn (standard deviation, SD)** = √Var, có cùng đơn vị với dữ liệu. Đó chính là σ ở Phần 2.

**Ví dụ:** hai lớp đều có điểm trung bình 7.
- Lớp A: mọi bạn đều được từ 6.5 đến 7.5 điểm, nên phương sai **nhỏ**.
- Lớp B: một nửa được 4 điểm, một nửa được 10 điểm, nên phương sai **lớn**.

**Liên hệ AI:** loss chính là **kỳ vọng** của sai số trên toàn bộ dữ liệu. Nếu gradient có **phương sai** lớn, quá trình huấn luyện sẽ dao động nhiều và khó hội tụ.

---

**Gõ code:** tạo file `lessons/01-math-foundations/06-probability-and-distributions/code/probability.py`:

```python
import math
import random


def factorial(n):
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def conditional_probability(p_a_and_b, p_b):
    return p_a_and_b / p_b


def bernoulli_pmf(k, p):
    return p if k == 1 else (1 - p)


def categorical_pmf(k, probs):
    return probs[k]


def poisson_pmf(k, lam):
    return (lam ** k) * math.exp(-lam) / factorial(k)


def uniform_pdf(x, a, b):
    if a <= x <= b:
        return 1.0 / (b - a)
    return 0.0


def normal_pdf(x, mu, sigma):
    coeff = 1.0 / (sigma * math.sqrt(2 * math.pi))
    exponent = -0.5 * ((x - mu) / sigma) ** 2
    return coeff * math.exp(exponent)


def expected_value(values, probabilities):
    return sum(v * p for v, p in zip(values, probabilities))


def variance(values, probabilities):
    mu = expected_value(values, probabilities)
    return sum(p * (v - mu) ** 2 for v, p in zip(values, probabilities))


if __name__ == "__main__":
    print(f"P(K | la hinh) = {conditional_probability(4/52, 12/52):.4f}")
    print(f"Bernoulli P(1), p=0.7: {bernoulli_pmf(1, 0.7)}")
    print(f"Categorical P(meo): {categorical_pmf(0, [0.7, 0.2, 0.1])}")
    print(f"Poisson P(k=2), lam=3: {poisson_pmf(2, 3):.4f}")
    print(f"Uniform pdf(0.5) tren [0, 2]: {uniform_pdf(0.5, 0, 2)}")
    print(f"Normal pdf(0), mu=0, sigma=1: {normal_pdf(0, 0, 1):.4f}")
    print(f"Normal pdf(0), mu=0, sigma=0.1: {normal_pdf(0, 0, 0.1):.4f}  (>1 van hop le)")

    die_values = [1, 2, 3, 4, 5, 6]
    die_probs = [1/6] * 6
    mu = expected_value(die_values, die_probs)
    var = variance(die_values, die_probs)
    print(f"Xuc xac: E[X] = {mu:.4f}, Var(X) = {var:.4f}, SD = {var ** 0.5:.4f}")
```

**Giải thích:**
- `import random` chưa dùng tới ở phần này. Lát nữa phần lấy mẫu ngẫu nhiên sẽ cần.
- `factorial` tính giai thừa bằng vòng lặp: nhân dần từ 2 tới n.
- Mỗi hàm `_pmf` hoặc `_pdf` là đúng công thức trong bảng ở Phần 2, viết thành code.
- `normal_pdf`:
  - `coeff` là hệ số đảm bảo tổng diện tích dưới đường cong bằng 1.
  - `exponent` âm và càng âm khi x càng xa μ, nên đường cong thấp dần ở hai bên.
- `[1/6] * 6` tạo danh sách gồm 6 phần tử, phần tử nào cũng là 1/6.

**Kết quả mong đợi** (mình đã chạy thử):
```
P(K | la hinh) = 0.3333
Bernoulli P(1), p=0.7: 0.7
Categorical P(meo): 0.7
Poisson P(k=2), lam=3: 0.2240
Uniform pdf(0.5) tren [0, 2]: 0.5
Normal pdf(0), mu=0, sigma=1: 0.3989
Normal pdf(0), mu=0, sigma=0.1: 3.9894  (>1 van hop le)
Xuc xac: E[X] = 3.5000, Var(X) = 2.9167, SD = 1.7078
```

Dòng σ = 0.1 cho thấy giá trị PDF bằng **3.99, lớn hơn 1**, đúng như đã nói ở Phần 2. Đường cong rất hẹp thì phải rất cao để tổng diện tích vẫn bằng 1.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 probability.py` trong thư mục `code/`, rồi nhắn "xong".

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> probability.py
> P(K | la hinh) = 0.3333
> Bernoulli P(1), p=0.7: 0.7
> Categorical P(meo): 0.7
> Poisson P(k=2), lam=3: 0.2240
> Uniform pdf(0.5) tren [0, 2]: 0.5
> Normal pdf(0), mu=0, sigma=1: 0.3989
> Normal pdf(0), mu=0, sigma=0.1: 3.9894  (>1 van hop le)
> Xuc xac: E[X] = 3.5000, Var(X) = 2.9167, SD = 1.7078

## Gia sư

*[công cụ: Bash]*

## Người học

> ```python
> def demonstrate_clt(dist_fn, n_samples, n_averages):
>     averages = []
>     for _ in range(n_averages):
>         samples = [dist_fn() for _ in range(n_samples)]
>         averages.append(sum(samples) / len(samples))
>     return averages
> ```
> 
> ### Step 7: Visualization
> 
> ```python
> import matplotlib.pyplot as plt
> 
> xs = [mu + sigma * (i - 500) / 100 for i in range(1001)]
> ys = [normal_pdf(x, mu, sigma) for x, mu, sigma in ...]
> plt.plot(xs, ys)
> ```
> 
> Full implementations with all visualizations are… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Normal pdf(0), mu=0, sigma=0.1: 3.9894  (>1 van hop le)
> Xuc xac: E[X] = 3.5000, Var(X) = 2.9167, SD = 1.7078
> Bernoulli p=0.7, ti le so 1: 0.6998
> Categorical: meo=6982, cho=1988, chim=1030
> Normal(165, 7): mean=164.97, sd=7.08, trong +-2sd: 95.4%
> 
> Trung binh cua 1 vien xuc xac (phang):
>    1.00 | ###############
>    1.50 | 
>    2.00 | ################
>    2.50 | 
>    3.00 | #################
>    3.50 | 
>    4.00 | ################
>    4.50 | 
>    5.00 | #################
>    5.50 | ###############
> Trung bin… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Normal(165, 7): mean=164.97, sd=7.08, trong +-2sd: 95.4%
> 
> Trung binh cua 1 vien xuc xac (phang):
>    1.00 | ###############
>    1.83 | ################
>    2.67 | #################
>    3.50 | ################
>    4.33 | #################
>    5.17 | ###############
> Trung binh cua 30 vien xuc xac (hinh chuong):
>    2.50 | 
>    2.73 | ####
>    2.96 | ###########
>    3.19 | ##########################
>    3.42 | ##########################
>    3.65 | ####################
>    3.88 | #######
>    4.11 | #
>    4.34 | 
>  … [đã cắt]

## Gia sư

Code chạy đúng: cả 8 dòng khớp với lần chạy thử của mình. **Phần 3 trên 5 xong.**

---

**Phần 4 trên 5: Lấy mẫu (sampling) và Định lý giới hạn trung tâm (Central Limit Theorem, CLT)**

**Lấy mẫu là gì?** Là "rút thăm" theo một phân phối. Phần 3 *tính* xác suất. Phần này *tạo ra* các con số ngẫu nhiên tuân theo xác suất đó.

**Liên hệ AI:**
- **ChatGPT chọn từ tiếp theo:** lấy mẫu từ một phân phối categorical.
- **Dropout:** tắt ngẫu nhiên một số nơ-ron, tức là lấy mẫu Bernoulli.
- **Khởi tạo trọng số:** lấy mẫu từ phân phối chuẩn.

**CLT, ý chính:** lấy **trung bình của nhiều số ngẫu nhiên độc lập**, thì các giá trị trung bình đó có dạng **hình chuông**, **dù phân phối ban đầu có hình gì đi nữa**.

**Ví dụ đời thường:**
- Tung 1 viên xúc xắc: mỗi mặt có khả năng như nhau, nên biểu đồ phẳng.
- Tung 30 viên rồi lấy trung bình: rất hiếm khi cả 30 viên cùng ra 1 hoặc cùng ra 6. Đa số lần, trung bình rơi gần 3.5. Biểu đồ thành hình chuông.

Đây là lý do phân phối chuẩn có mặt ở khắp nơi. Sai số đo đạc, chiều cao, hay nhiễu trong gradient đều là **tổng của rất nhiều yếu tố nhỏ**.

---

**Bước 1 trên 2:** chèn các hàm sau vào `probability.py`, **ngay trên dòng `if __name__`**, sát lề trái:

```python
def sample_bernoulli(p, n=1):
    return [1 if random.random() < p else 0 for _ in range(n)]


def sample_categorical(probs, n=1):
    cumulative = []
    total = 0
    for p in probs:
        total += p
        cumulative.append(total)
    samples = []
    for _ in range(n):
        r = random.random()
        for i, c in enumerate(cumulative):
            if r <= c:
                samples.append(i)
                break
    return samples


def sample_normal_box_muller(mu, sigma, n=1):
    samples = []
    for _ in range(n):
        u1 = random.random()
        u2 = random.random()
        z = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
        samples.append(mu + sigma * z)
    return samples


def demonstrate_clt(dist_fn, n_samples, n_averages):
    averages = []
    for _ in range(n_averages):
        samples = [dist_fn() for _ in range(n_samples)]
        averages.append(sum(samples) / len(samples))
    return averages


def text_histogram(values, bins=10):
    lo, hi = min(values), max(values)
    width = (hi - lo) / bins
    counts = [0] * bins
    for v in values:
        i = min(int((v - lo) / width), bins - 1)
        counts[i] += 1
    for i, c in enumerate(counts):
        print(f"  {lo + i * width:5.2f} | {'#' * (c // 20)}")
```

**Giải thích:**
- `random.random()` trả về một số ngẫu nhiên đều trong [0, 1). Đây là "viên gạch" để tạo mọi phân phối khác.
- **`sample_bernoulli`:** nếu số ngẫu nhiên nhỏ hơn `p` thì trả về 1. Vì vậy 1 xuất hiện với tỉ lệ đúng bằng `p`.
- **`sample_categorical`:** chia đoạn [0, 1] thành các khúc dài đúng bằng xác suất của từng lớp.
  - Ví dụ với `[0.7, 0.2, 0.1]`, mốc cộng dồn là `[0.7, 0.9, 1.0]`.
  - Số ngẫu nhiên rơi vào khúc nào thì chọn lớp đó. Giống quay một vòng quay may mắn có các ô to nhỏ khác nhau.
- **`sample_normal_box_muller`:** một công thức biến 2 số đều thành 1 số theo phân phối chuẩn. Không cần thuộc, chỉ cần biết nó tồn tại.
  - Nhân với `sigma` rồi cộng `mu` để dời và giãn đường cong chuông.
- **`demonstrate_clt`:** lặp `n_averages` lần. Mỗi lần lấy `n_samples` số ngẫu nhiên rồi tính trung bình.
- **`text_histogram`:** vẽ biểu đồ cột bằng dấu `#` ngay trong terminal, không cần cài thư viện vẽ.
  - Mỗi dấu `#` là 20 giá trị.
  - `min(..., bins - 1)` để giá trị lớn nhất không rơi ra ngoài cột cuối.

**Bước 2 trên 2:** gõ thêm vào **cuối** khối `if __name__ == "__main__":`, thụt 4 dấu cách:

```python
    random.seed(0)
    coins = sample_bernoulli(0.7, 10000)
    print(f"Bernoulli p=0.7, ti le so 1: {sum(coins) / len(coins):.4f}")

    picks = sample_categorical([0.7, 0.2, 0.1], 10000)
    print(f"Categorical: meo={picks.count(0)}, cho={picks.count(1)}, chim={picks.count(2)}")

    heights = sample_normal_box_muller(165, 7, 10000)
    m = sum(heights) / len(heights)
    sd = (sum((h - m) ** 2 for h in heights) / len(heights)) ** 0.5
    trong_2sd = sum(1 for h in heights if abs(h - m) <= 2 * sd) / len(heights)
    print(f"Normal(165, 7): mean={m:.2f}, sd={sd:.2f}, trong +-2sd: {trong_2sd:.1%}")

    die = lambda: random.randint(1, 6)
    print("\nTrung binh cua 1 vien xuc xac (phang):")
    text_histogram(demonstrate_clt(die, 1, 2000), bins=6)
    print("Trung binh cua 30 vien xuc xac (hinh chuong):")
    text_histogram(demonstrate_clt(die, 30, 2000))
```

- `lambda: random.randint(1, 6)` là một hàm ngắn, không có tên, mỗi lần gọi thì tung 1 viên xúc xắc.
- `{trong_2sd:.1%}` in dưới dạng phần trăm, ví dụ `95.4%`.

**Kết quả mong đợi** (mình đã chạy thử; đây là phần cuối của output):
```
Bernoulli p=0.7, ti le so 1: 0.6998
Categorical: meo=6982, cho=1988, chim=1030
Normal(165, 7): mean=164.97, sd=7.08, trong +-2sd: 95.4%

Trung binh cua 1 vien xuc xac (phang):
   1.00 | ###############
   1.83 | ################
   2.67 | #################
   3.50 | ################
   4.33 | #################
   5.17 | ###############
Trung binh cua 30 vien xuc xac (hinh chuong):
   2.50 |
   2.73 | ####
   2.96 | ###########
   3.19 | ##########################
   3.42 | ##########################
   3.65 | ####################
   3.88 | #######
   4.11 | #
   4.34 |
   4.57 |
```

**Đọc kết quả:**
- Tỉ lệ lấy mẫu gần đúng xác suất: 0.6998 so với 0.7, và mèo/chó/chim ≈ 70/20/10%.
- 95.4% chiều cao nằm trong ±2σ, đúng quy tắc 95%.
- Biểu đồ 1 viên xúc xắc phẳng. Biểu đồ trung bình 30 viên thành **hình chuông** quanh 3.5. Đó chính là CLT.

**Việc tiếp theo, dưới 2 phút:** gõ Bước 1 rồi Bước 2, lưu, chạy `python3 probability.py`, rồi nhắn "xong".

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Bernoulli p=0.7, ti le so 1: 0.6998
> Normal(165, 7): mean=164.97, sd=7.08, trong +-2sd: 3699.6%
> 
> Trung binh cua 1 vien xuc xac (phang):
>  1.00 | ###############
>  1.83 | ################
>  2.67 | #################
>  3.50 | ################
>  4.33 | #################
>  5.17 | ###############
> Trung binh cua 30 vien xuc xac (hinh chuong):
>  2.50 | 
>  2.73 | ####
>  2.96 | ###########
>  3.19 | ##########################
>  3.42 | ##########################
>  3.65 | ####################
>  3.88 | #######
>  4.11 | #
>  4… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> 116:    picks = sample_categorical([0.7, 0.2, 0.1], 10000)
> 120:    trong_2sd = sum((h - m) ** 2 for h in heights if abs(h - m) <= 2 * sd) / len(heights)
> 121:    print(f"Normal(165, 7): mean={m:.2f}, sd={sd:.2f}, trong +-2sd: {trong_2sd:.1%}")

## Gia sư

Phần lấy mẫu chạy được, và hai biểu đồ CLT đúng. Còn 2 lỗi gõ:

**Lỗi 1: thiếu dòng in Categorical.** Sau dòng 116 (`picks = ...`), bạn chưa gõ dòng `print`. Thêm vào ngay dưới dòng 116, thụt 4 dấu cách:
```python
    print(f"Categorical: meo={picks.count(0)}, cho={picks.count(1)}, chim={picks.count(2)}")
```

**Lỗi 2: dòng 120 in ra `3699.6%`.** Bạn đã chép nhầm biểu thức từ dòng `sd` phía trên:
```python
    trong_2sd = sum((h - m) ** 2 for h in heights if abs(h - m) <= 2 * sd) / len(heights)
```
Dòng này cộng các **bình phương độ lệch**, nên ra một con số lớn chứ không phải tỉ lệ. Mục đích của dòng là **đếm** số người nằm trong ±2σ, nên mỗi người chỉ cần cộng 1:
```python
    trong_2sd = sum(1 for h in heights if abs(h - m) <= 2 * sd) / len(heights)
```
`sum(1 for ... if ...)` là cách đếm có bao nhiêu phần tử thỏa điều kiện.

**Việc tiếp theo, dưới 2 phút:** sửa 2 chỗ, lưu, chạy lại. Kết quả đúng phải có dòng `Categorical: meo=6982, cho=1988, chim=1030` và `trong +-2sd: 95.4%`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Bernoulli p=0.7, ti le so 1: 0.6998
> Categorical: meo=0, cho=0, chim=0
> Normal(165, 7): mean=164.97, sd=7.08, trong +-2sd: 3699.6%
> Softmax: [0.659, 0.2424, 0.0986] | tong = 1.0
> Log-softmax: [-0.417, -1.417, -2.317]
> Softmax logits lon: [0.09, 0.2447, 0.6652]
> Khong tru max -> math range error
> Loss khi dap an la lop 0 (mo hinh tu tin dung): 0.417
> Loss khi dap an la lop 2 (mo hinh doan sai):   2.317
> 50 tu nhan truc tiep: 1.000000000000001e-100 | 500 tu: 0.0
> 50 tu dung log: -230.26 | 500 tu: -2302.59

## Gia sư

*[công cụ: Bash]*

## Người học

> 53:def sample_categorical(probs, n=1):
> 54-    cumulative = []
> 55-    total = 0
> 56-    for p in probs:
> 57-        total += 0
> 58-        cumulative.append(total)
> 59-    samples = []
> 60-    for _ in range(n):
> 61-        r = random.random()
> 62-        for i, c in enumerate(cumulative):
> 63-            if r <= c:
> 64-                samples.append(i)
> 65-                break
> 66-    return samples
> 67-
> 68-
> 121:    trong_2sd = sum((h - m) ** 2 for h in heights if abs(h - m) <= 2 * sd) / len(heights)

## Gia sư

Dòng in Categorical đã có, nhưng còn 2 lỗi:

**Lỗi 1: dòng 57, trong hàm `sample_categorical`.**
```python
        total += 0
```
**Nguyên nhân:** cộng 0 nên mốc cộng dồn luôn là `[0, 0, 0]`. Số ngẫu nhiên `r` không bao giờ ≤ 0, nên không lớp nào được chọn, và cả 3 số đếm đều bằng 0. Đây là lý do dòng `meo=0, cho=0, chim=0`.
**Cách sửa:**
```python
        total += p
```

**Lỗi 2: dòng 121 chưa được sửa.** Có thể bạn quên lưu file. Dòng này vẫn là `sum((h - m) ** 2 for ...`. Cần đổi thành:
```python
    trong_2sd = sum(1 for h in heights if abs(h - m) <= 2 * sd) / len(heights)
```

**Việc tiếp theo, dưới 2 phút:** sửa 2 chỗ, **lưu bằng Ctrl+S**, chạy lại. Kết quả đúng là `meo=6982, cho=1988, chim=1030` và `95.4%`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Bernoulli p=0.7, ti le so 1: 0.6998
> Categorical: meo=6982, cho=1988, chim=1030
> Normal(165, 7): mean=164.97, sd=7.08, trong +-2sd: 95.4%

## Gia sư

*[công cụ: Bash]*

## Người học

> b0aa8d4 wip: 01-math-foundations/06 probability.py

## Gia sư

Cả 3 dòng đều đúng: `meo=6982, cho=1988, chim=1030` và `95.4%`. Mình đã lưu vào git, commit `b0aa8d4`. **Phần 4 trên 5 xong.**

---

**Phần 5 trên 5: Softmax, log xác suất và loss cross-entropy**

Đây là phần dùng nhiều nhất trong AI thực tế. Lớp cuối của hầu hết mô hình phân loại, kể cả ChatGPT, đều đi qua softmax.

**1. Softmax: biến điểm số thành xác suất**

Lớp cuối của mạng nơ-ron cho ra **điểm số thô (logits)**, ví dụ `[2.0, 1.0, 0.1]` cho mèo/chó/chim. Các điểm này có thể âm và tổng không bằng 1, nên chưa phải xác suất.

**Ví dụ đời thường:** chia tiền thưởng theo điểm thi đua. Ai điểm cao thì được phần lớn hơn, và tổng tiền thưởng luôn bằng 100%.
```
softmax(zᵢ) = exp(zᵢ) / tổng của mọi exp(zⱼ)
```
- `exp` biến mọi số thành số dương, và **khuếch đại chênh lệch**: điểm cao hơn một chút thì được phần lớn hơn hẳn.
- Chia cho tổng để tổng các xác suất bằng 1.

**Mẹo chống tràn số:** `exp(1000)` quá lớn, máy tính báo lỗi. Ta **trừ đi số lớn nhất** trước khi tính `exp`: `[1000, 1001, 1002]` thành `[-2, -1, 0]`. Kết quả softmax **không đổi**, vì trừ cùng một số ở mọi phần tử thì tỉ lệ giữa chúng giữ nguyên.

**2. Log xác suất: tránh tràn số dưới (underflow)**

Xác suất một câu 500 từ là tích của 500 số nhỏ như 0.01. Kết quả là 10⁻¹⁰⁰⁰, nhỏ tới mức máy tính làm tròn thành **0**.

**Mẹo:** lấy `log`, vì `log(a × b) = log a + log b`. Phép nhân thành phép cộng, và tổng `-2302.59` vẫn là một con số bình thường.

**3. Cross-entropy: loss của bài toán phân loại**
```
loss = −log(xác suất mô hình gán cho đáp án đúng)
```
- Mô hình gán xác suất **cao** cho đáp án đúng, ví dụ 0.66, thì loss **nhỏ** (0.42).
- Mô hình gán xác suất **thấp** cho đáp án đúng, ví dụ 0.10, thì loss **lớn** (2.32).
- Xác suất càng gần 0 thì loss càng lớn, tức là mô hình bị **phạt nặng** khi tự tin vào đáp án sai.

---

**Gõ code:** tạo file `code/softmax.py`:

```python
import math


def softmax(logits):
    max_logit = max(logits)
    shifted = [z - max_logit for z in logits]
    exps = [math.exp(z) for z in shifted]
    total = sum(exps)
    return [e / total for e in exps]


def log_softmax(logits):
    max_logit = max(logits)
    shifted = [z - max_logit for z in logits]
    log_sum_exp = max_logit + math.log(sum(math.exp(z) for z in shifted))
    return [z - log_sum_exp for z in logits]


def cross_entropy_loss(logits, target_index):
    log_probs = log_softmax(logits)
    return -log_probs[target_index]


logits = [2.0, 1.0, 0.1]
probs = softmax(logits)
print("Softmax:", [round(p, 4) for p in probs], "| tong =", round(sum(probs), 4))
print("Log-softmax:", [round(x, 4) for x in log_softmax(logits)])

big = [1000.0, 1001.0, 1002.0]
print("Softmax logits lon:", [round(p, 4) for p in softmax(big)])
try:
    [math.exp(z) for z in big]
except OverflowError as e:
    print("Khong tru max ->", e)

print("Loss khi dap an la lop 0 (mo hinh tu tin dung):", round(cross_entropy_loss(logits, 0), 4))
print("Loss khi dap an la lop 2 (mo hinh doan sai):  ", round(cross_entropy_loss(logits, 2), 4))

p = 0.01
print("50 tu nhan truc tiep:", p ** 50, "| 500 tu:", p ** 500)
print("50 tu dung log:", round(50 * math.log(p), 2), "| 500 tu:", round(500 * math.log(p), 2))
```

**Giải thích:**
- `log_softmax` tính `log(softmax)` theo cách an toàn: `log softmax(zᵢ) = zᵢ − log(tổng exp)`.
  - Phần `log(tổng exp)` (gọi là **log-sum-exp**) cũng dùng mẹo trừ max.
  - PyTorch tính cross-entropy đúng theo cách này.
- `cross_entropy_loss` lấy log-xác suất của đáp án đúng rồi đổi dấu.
- `try / except OverflowError` cho thấy điều xảy ra nếu **không** trừ max: Python báo lỗi tràn số.

**Kết quả mong đợi** (mình đã chạy thử):
```
Softmax: [0.659, 0.2424, 0.0986] | tong = 1.0
Log-softmax: [-0.417, -1.417, -2.317]
Softmax logits lon: [0.09, 0.2447, 0.6652]
Khong tru max -> math range error
Loss khi dap an la lop 0 (mo hinh tu tin dung): 0.417
Loss khi dap an la lop 2 (mo hinh doan sai):   2.317
50 tu nhan truc tiep: 1.000000000000001e-100 | 500 tu: 0.0
50 tu dung log: -230.26 | 500 tu: -2302.59
```

**Đọc kết quả:**
- Tổng softmax = 1. Logits `[1000, 1001, 1002]` vẫn tính được nhờ mẹo trừ max.
- Đoán sai thì loss cao gấp khoảng 5.5 lần đoán đúng.
- 500 từ nhân trực tiếp ra **0.0** (underflow). Dùng log thì ra **-2302.59**, vẫn tính tiếp được.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 softmax.py` trong thư mục `code/`, rồi nhắn "xong".

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Softmax: [0.659, 0.2424, 0.0986] | tong = 1.0
> Log-softmax: [-0.417, -1.417, -2.317]
> Softmax logits lon: [-0.417, -1.417, -2.317]
> Khong tru max -> math range error
> Loss khi dap an la lop 0 (mo hinh tu tin dung): 0.417
> Loss khi dap an la lop 2 (mo hinh doan sai):   2.317
> 50 tu nhan truc tiep: 1.000000000000001e-100 | 500 tu: 0.0
> 50 tu dung log: -230.26 | 500 tu: -2302.59

## Gia sư

*[công cụ: Bash]*

## Người học

> 30:print("Softmax logits lon:", [round(p, 4) for p in log_softmax(logits)])
> {"content_type":"terminal","tokens_before":25,"tokens_after":25,"token_count_basis":"o200k_base","ratio":0,"basis":"inferred"}

## Gia sư

Đúng 7 trên 8 dòng. Còn 1 lỗi gõ:

**Lỗi ở dòng 30:**
```python
print("Softmax logits lon:", [round(p, 4) for p in log_softmax(logits)])
```
**Nguyên nhân:** dòng này gọi `log_softmax(logits)` với `logits` nhỏ, nên chỉ in lại đúng dòng Log-softmax ở trên. Nó cần gọi `softmax(big)` để thử mẹo trừ max với các logits lớn `[1000, 1001, 1002]`.

**Cách sửa:**
```python
print("Softmax logits lon:", [round(p, 4) for p in softmax(big)])
```

**Việc tiếp theo, dưới 2 phút:** sửa, lưu, chạy lại. Kết quả đúng là `Softmax logits lon: [0.09, 0.2447, 0.6652]`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Softmax logits lon: [0.09, 0.2447, 0.6652]

## Gia sư

Dòng 3 đã đúng: `[0.09, 0.2447, 0.6652]`. **Phần 5 trên 5 xong. Lý thuyết và code của Bài 6 đã xong.**

Bạn đã có đủ bộ công cụ xác suất:
- PMF và PDF của 5 phân phối,
- kỳ vọng và phương sai,
- lấy mẫu ngẫu nhiên và định lý giới hạn trung tâm (CLT),
- softmax, log-softmax và loss cross-entropy.

Đây là nền tảng cho lớp đầu ra của mọi mô hình phân loại.

**Bài tập của bài gốc (4 bài):**
1. Lấy mẫu phân phối mũ (exponential) bằng phương pháp biến đổi ngược (inverse transform).
2. Bảng xác suất đồng thời của 2 xúc xắc gian, rồi kiểm tra chúng có độc lập không.
3. Tính loss cross-entropy cho bộ phân loại 5 lớp. Bài này dùng ngay hàm bạn vừa viết, đáp án khoảng 0.421.
4. Cộng log xác suất của một câu 50 từ.

**Việc tiếp theo, dưới 2 phút:** chọn một trong hai:
- **(a)** xem lời giải bài tập;
- **(b)** bỏ qua bài tập, mình ghi chép rồi đóng Bài 6.

## Người học

b
