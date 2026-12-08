## Gia sư

*[công cụ: Bash]*

## Người học

> # Chain Rule & Automatic Differentiation
> 
> > The chain rule is the engine behind every neural network that learns.
> 
> **Type:** Build
> **Language:** Python
> **Prerequisites:** Phase 1, Lesson 04 (Derivatives & Gradients)
> **Time:** ~90 minutes
> 
> ## Learning Objectives
> 
> - Build a minimal autograd engine (Value class) that records operations and computes gradients via reverse-mode autodiff
> - Implement forward and backward passes through a computation graph using topological sort
> - Construct and train a m… [đã cắt]

## Gia sư

Đã pull về 4 commit mới. Đó là Bài 4 (Giải tích cho ML), bạn đã học xong trên máy khác. `upstream` đang ở đúng commit đã ghim, không cần cập nhật.

**Bài hiện tại: Bài 5, Quy tắc chuỗi và tự động tính đạo hàm (`01-math-foundations/05-chain-rule-and-autodiff`), khoảng 90 phút.** Mình đã tạo thư mục `lessons/01-math-foundations/05-chain-rule-and-autodiff/`.

**Mục tiêu (4 việc):**
1. Tự viết một "bộ máy tính đạo hàm tự động" nhỏ (lớp `Value`), giống phiên bản thu nhỏ của PyTorch.
2. Hiểu lượt tính xuôi (forward pass) và lượt tính ngược (backward pass) trên một đồ thị tính toán.
3. Huấn luyện một mạng nơ-ron nhỏ giải bài toán XOR, chỉ bằng code tự viết.
4. Kiểm tra gradient tự động bằng cách so với đạo hàm số đã học ở Bài 4.

---

**Phần 1 trên 5: Quy tắc chuỗi (chain rule)**

**Ví dụ đời thường:** bánh răng nối nhau.
- Bánh răng A quay 1 vòng thì B quay 3 vòng.
- B quay 1 vòng thì C quay 2 vòng.
- Vậy A quay 1 vòng thì C quay **3 × 2 = 6** vòng.

Tốc độ thay đổi qua một chuỗi bằng **tích** tốc độ của từng mắt xích.

**Định nghĩa:** nếu `y = f(g(x))` thì
```
dy/dx = dy/dg × dg/dx
```
Nhắc lại từ Bài 4: đạo hàm `dy/dx` là "x nhích một chút thì y nhích bao nhiêu".

**Ví dụ:** `y = sin(x²)`
- Mắt xích trong: `g = x²`, đạo hàm `dg/dx = 2x`.
- Mắt xích ngoài: `y = sin(g)`, đạo hàm `dy/dg = cos(g)`.
- Nhân lại: `dy/dx = cos(x²) · 2x`.

**Vì sao AI cần quy tắc này?** Một mạng nơ-ron là một chuỗi rất dài các phép tính lồng nhau: nhân ma trận, cộng bias, ReLU, rồi lại nhân ma trận, rồi tính sai số (loss). Muốn biết "chỉnh trọng số `w` một chút thì loss đổi bao nhiêu", ta nhân các đạo hàm dọc theo cả chuỗi. Mỗi lớp của mạng là một mắt xích.

Mạng có hàng triệu trọng số, nên không thể tính tay. Ta cần một thuật toán tự làm việc này, gọi là **autodiff** (automatic differentiation, tự động tính đạo hàm). PyTorch chính là một bộ autodiff. Trong bài này bạn sẽ tự viết một bản nhỏ.

**Từ vựng:**

| Thuật ngữ | Nghĩa |
|---|---|
| chain rule | quy tắc chuỗi: nhân đạo hàm dọc theo chuỗi hàm lồng nhau |
| autodiff | máy tự tính đạo hàm chính xác cho mọi phép tính |
| loss | sai số giữa dự đoán và đáp án đúng, càng nhỏ càng tốt |

**Việc tiếp theo, dưới 2 phút:** nhắn "tiếp" để sang Phần 2, đồ thị tính toán (computational graph): cách autodiff "ghi lại" từng phép tính để tính đạo hàm ngược về.

## Người học

tiep

## Gia sư

Đã nhận "tiếp". **Phần 1 trên 5 xong.**

---

**Phần 2 trên 5: Đồ thị tính toán (computational graph)**

**Ví dụ đời thường:** một công thức nấu ăn viết dạng sơ đồ. Bột và trứng trộn thành hỗn hợp, hỗn hợp cộng đường thành bột bánh, bột bánh nướng lên thành bánh. Mỗi bước là một **nút** (node). Mũi tên chỉ nguyên liệu nào đi vào bước nào.

Nếu bánh quá ngọt, bạn lần **ngược** sơ đồ để tìm lỗi: từ bánh về bột bánh, rồi tới lượng đường. Autodiff làm đúng như vậy với đạo hàm.

**Ví dụ:** `y = relu(x1 * x2 + b)` với `x1 = 2`, `x2 = 3`, `b = 1`.

**Lượt xuôi (forward pass): tính giá trị từ đầu vào ra đầu ra**
```
x1 = 2 ─┐
        ├─ (*) ── a = 6 ─┐
x2 = 3 ─┘                ├─ (+) ── c = 7 ── relu ── y = 7
b  = 1 ──────────────────┘
```

**Lượt ngược (backward pass): tính đạo hàm từ đầu ra về đầu vào**

Bắt đầu với `dy/dy = 1`, vì y nhích 1 thì y nhích 1. Đi lùi từng nút, mỗi nút **nhân** gradient từ phía sau với đạo hàm của riêng nó (đạo hàm cục bộ, local derivative):

| Nút | Đạo hàm cục bộ | Gradient (đạo hàm của y theo nút đó) |
|---|---|---|
| `relu` | c = 7 > 0 nên relu' = 1 | dy/dc = 1 × 1 = **1** |
| `+` | cộng thì đạo hàm theo mỗi đầu vào là 1 | dy/da = 1, dy/db = **1** |
| `*` | `a = x1·x2`, nên da/dx1 = **x2** = 3 và da/dx2 = **x1** = 2 | dy/dx1 = 1 × 3 = **3**, dy/dx2 = 1 × 2 = **2** |

**Hai quy tắc cục bộ cần nhớ:**
- **Phép cộng `+`:** chuyển nguyên gradient cho cả hai đầu vào, như chia đều một tin nhắn cho hai người.
- **Phép nhân `*`:** mỗi đầu vào nhận gradient **nhân với giá trị của đầu vào kia**. Gradient của `x1` có `x2` trong đó, và ngược lại.

**Đọc kết quả:** `dy/dx1 = 3` nghĩa là nhích `x1` thêm 0.01 thì `y` tăng khoảng 0.03. Đó chính là thông tin gradient descent ở Bài 4 cần để chỉnh trọng số.

**Vì sao đi ngược mà không đi xuôi?** Có hai cách tính:
- **Chế độ xuôi (forward mode):** mỗi lần đi chỉ tính được đạo hàm theo **một** đầu vào.
- **Chế độ ngược (reverse mode):** một lần đi lùi tính được đạo hàm theo **mọi** đầu vào cùng lúc.

Mạng nơ-ron có hàng triệu trọng số nhưng chỉ có 1 giá trị loss. Vì vậy chế độ ngược nhanh hơn hàng triệu lần. Cách làm này có tên là **lan truyền ngược (backpropagation)**.

**Việc tiếp theo, dưới 2 phút:** nhắn "tiếp" để sang Phần 3: gõ lớp `Value`, viên gạch đầu tiên của bộ autodiff.

## Người học

tiep

## Gia sư

*[công cụ: Bash]*

## Người học

>         return out
> 
>     def __mul__(self, other):
>         other = other if isinstance(other, Value) else Value(other)
>         out = Value(self.data * other.data, (self, other), '*')
>         def _backward():
>             self.grad += other.data * out.grad
>             other.grad += self.data * out.grad
>         out._backward = _backward
>         return out
> 
>     def relu(self):
>         out = Value(max(0, self.data), (self,), 'relu')
>         def _backward():
>             self.grad += (1.0 if out.data > … [đã cắt]

## Gia sư

**Phần 3 trên 5: Lớp `Value`, viên gạch của bộ autodiff**

**Ví dụ đời thường:** mỗi con số được bỏ vào một **hộp có nhãn**. Nhãn ghi bốn thứ:
1. giá trị của số,
2. gradient của nó, ban đầu bằng 0,
3. nó được tạo ra từ những hộp nào,
4. cách chuyển gradient ngược về cho các hộp đó.

Khi bạn tính `a * b`, kết quả là một hộp mới, và nhãn của hộp mới ghi "tôi sinh ra từ `a` và `b` bằng phép nhân". Nhờ những nhãn này, sau đó ta lần ngược lại được cả sơ đồ.

Tạo file `lessons/01-math-foundations/05-chain-rule-and-autodiff/code/autograd.py` và gõ:

```python
class Value:
    def __init__(self, data, children=(), op=''):
        self.data = data
        self.grad = 0.0
        self._backward = lambda: None
        self._prev = set(children)
        self._op = op

    def __repr__(self):
        return f"Value(data={self.data:.4f}, grad={self.grad:.4f})"

    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), '+')
        def _backward():
            self.grad += out.grad
            other.grad += out.grad
        out._backward = _backward
        return out

    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), '*')
        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _backward
        return out

    def relu(self):
        out = Value(max(0, self.data), (self,), 'relu')
        def _backward():
            self.grad += (1.0 if out.data > 0 else 0.0) * out.grad
        out._backward = _backward
        return out


if __name__ == "__main__":
    x1, x2, b = Value(2.0), Value(3.0), Value(1.0)
    a = x1 * x2
    c = a + b
    y = c.relu()
    print("a =", a, "| tao tu phep", a._op)
    print("c =", c, "| tao tu phep", c._op)
    print("y =", y, "| tao tu phep", y._op)
```

**Giải thích phần `__init__`:**
- `data` là giá trị số, `grad` là gradient, ban đầu `0.0`.
- `_backward` là hàm chuyển gradient ngược về. Mặc định nó là `lambda: None`, một hàm không làm gì, dành cho các số đầu vào vì chúng không sinh ra từ đâu cả.
- `_prev` là tập các hộp "cha mẹ" đã tạo ra hộp này. `_op` là tên phép tính, để in ra cho dễ đọc.

**Giải thích một phép tính, lấy `__mul__` làm mẫu:**
- `other = other if isinstance(...) else Value(other)`: nếu `other` là số thường, ví dụ `2`, thì bỏ nó vào hộp `Value`. Nhờ vậy viết được `a * 2`.
- `out = Value(..., (self, other), '*')` tạo hộp kết quả và ghi nhớ hai cha mẹ.
- `def _backward()` bên trong được gọi là **closure**: một hàm "nhớ" các biến `self`, `other`, `out` ở thời điểm nó được tạo. Hàm này **chưa chạy ngay**. Nó được cất vào `out._backward` để lát nữa, ở lượt ngược, mới gọi.
- Thân hàm chính là quy tắc cục bộ ở Phần 2: phép nhân chuyển `giá trị đầu vào kia × gradient phía sau`.
- `+=` (cộng dồn) thay vì `=`, vì một hộp có thể được dùng ở **nhiều chỗ**. Khi đó gradient từ mọi chỗ phải được cộng lại. Ví dụ với `x * x`, cả hai nhánh đều chuyển gradient về cùng một `x`.

**`relu`:** đạo hàm bằng 1 nếu đầu ra dương, bằng 0 nếu không. Nút bị tắt thì không chuyển gradient về.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 autograd.py` trong thư mục `code/`. Lúc này `grad` vẫn là `0.0` vì chưa có lượt ngược. Phần 4 sẽ thêm hàm `backward()`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> autograd.py
> a = Value(data=6.0000, grad=0.0000) | tao tu phep *
> c = Value(data=7.0000, grad=0.0000) | tao tu phep +
> y = Value(data=7.0000, grad=0.0000) | tao tu phep relu

## Gia sư

Lượt xuôi chạy đúng: `a = 6`, `c = 7`, `y = 7`, khớp sơ đồ ở Phần 2. Mọi `grad` vẫn bằng `0`, đúng như dự đoán vì chưa có lượt ngược. **Phần 3 trên 5 xong.**

---

**Phần 4 trên 5: Hàm `backward()`, chạy lượt ngược**

**Vấn đề:** mỗi hộp đã có sẵn hàm `_backward` riêng. Nhưng phải gọi chúng **theo đúng thứ tự**: một hộp chỉ được chuyển gradient về cho cha mẹ **sau khi** nó đã nhận đủ gradient từ mọi hộp phía sau.

**Ví dụ đời thường:** xếp lịch mặc quần áo. Phải mặc tất trước giày, áo sơ mi trước cà vạt. Một danh sách sắp xếp sao cho "việc phụ thuộc luôn đứng sau việc nó cần" gọi là **sắp xếp tô-pô (topological sort)**. Lượt ngược chỉ cần đi danh sách đó **theo chiều ngược lại**.

**Bước 1 trên 2:** chèn hàm này **bên trong `class Value`**, ngay dưới `relu`, trước dòng `if __name__`. Thụt 4 dấu cách:

```python
    def backward(self):
        topo = []
        visited = set()

        def build_topo(v):
            if v not in visited:
                visited.add(v)
                for child in v._prev:
                    build_topo(child)
                topo.append(v)

        build_topo(self)

        self.grad = 1.0
        for v in reversed(topo):
            v._backward()
```

**Giải thích:**
- `build_topo(v)` gọi đệ quy: trước khi thêm `v` vào danh sách, nó thêm **mọi cha mẹ** của `v` trước. Kết quả là `topo` xếp từ đầu vào tới đầu ra: `x1, x2, a, b, c, y`.
- `visited` đánh dấu các hộp đã đi qua, để một hộp dùng ở nhiều chỗ không bị thêm hai lần.
- `self.grad = 1.0` là "hạt giống" `dy/dy = 1`.
- `reversed(topo)` đi từ `y` về `x1`, và gọi `_backward()` của từng hộp. Mỗi lần gọi là một bước nhân của quy tắc chuỗi.

**Bước 2 trên 2:** sửa phần `if __name__ == "__main__":` ở cuối file thành:

```python
if __name__ == "__main__":
    x1, x2, b = Value(2.0), Value(3.0), Value(1.0)
    a = x1 * x2
    c = a + b
    y = c.relu()
    y.backward()
    print("y  =", y)
    print("x1 =", x1, "(mong doi grad = 3)")
    print("x2 =", x2, "(mong doi grad = 2)")
    print("b  =", b, "(mong doi grad = 1)")
```

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 autograd.py`. Ba gradient `3`, `2`, `1` phải khớp đúng bảng bạn đã tính tay ở Phần 2.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> y=  Value(data=7.0000, grad=1.0000)
> x1 = Value(data=2.0000, grad=3.0000) (mong doi grad = 3)
> x2 = Value(data=3.0000, grad=2.0000) (mong doi grad = 2)
> b = Value(data=1.0000, grad=1.0000) (mong doi grad = 1)

## Gia sư

Cả ba gradient khớp với kết quả tính tay: `x1 = 3`, `x2 = 2`, `b = 1`. Bạn vừa tự viết được bộ autodiff đầu tiên, chạy theo đúng nguyên lý của PyTorch. **Phần 4 trên 5 xong.**

---

**Phần 5 trên 5: Thêm phép toán để bộ autodiff đủ dùng cho mạng nơ-ron**

Đến giờ `Value` mới có `+`, `*` và `relu`. Để tính loss và huấn luyện mạng, cần thêm phép trừ, chia, lũy thừa, `exp`, `log` và `tanh`.

**Mẹo hay:** phép trừ và phép chia **không cần quy tắc đạo hàm riêng**:
- `a − b = a + (−1)·b`, tức là chỉ dùng lại `+` và `*`.
- `a / b = a · b⁻¹`, tức là dùng lại `*` và lũy thừa `**`.

Quy tắc chuỗi tự lo phần còn lại.

**Chèn vào bên trong `class Value`, dưới `relu` và trước `backward`, thụt 4 dấu cách:**

```python
    def __neg__(self):
        return self * -1

    def __sub__(self, other):
        return self + (-other)

    def __radd__(self, other):
        return self + other

    def __rmul__(self, other):
        return self * other

    def __rsub__(self, other):
        return other + (-self)

    def __pow__(self, n):
        out = Value(self.data ** n, (self,), f'**{n}')
        def _backward():
            self.grad += n * (self.data ** (n - 1)) * out.grad
        out._backward = _backward
        return out

    def __truediv__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        return self * (other ** -1)

    def exp(self):
        e = math.exp(self.data)
        out = Value(e, (self,), 'exp')
        def _backward():
            self.grad += e * out.grad
        out._backward = _backward
        return out

    def log(self):
        out = Value(math.log(self.data), (self,), 'log')
        def _backward():
            self.grad += (1.0 / self.data) * out.grad
        out._backward = _backward
        return out

    def tanh(self):
        t = math.tanh(self.data)
        out = Value(t, (self,), 'tanh')
        def _backward():
            self.grad += (1 - t ** 2) * out.grad
        out._backward = _backward
        return out
```

**Và thêm `import math` ở dòng đầu tiên của file**, trên `class Value`.

**Giải thích:**
- `__neg__` cho phép viết `-a`.
- `__radd__`, `__rmul__`, `__rsub__` ("r" là reversed, đảo vế): cho phép viết `2 + a`, `2 * a`, `2 - a`, tức số thường đứng **bên trái**. Không có chúng, Python sẽ báo lỗi, vì số `2` không biết cách cộng với một `Value`.
- Bảng quy tắc đạo hàm cục bộ (đều đã gặp ở Bài 4):

| Phép | Đạo hàm cục bộ | Dùng ở đâu trong AI |
|---|---|---|
| `x ** n` | `n · x^(n−1)` | loss bình phương: (dự đoán − đáp án)² |
| `exp(x)` | `exp(x)`, đạo hàm của chính nó | softmax |
| `log(x)` | `1 / x` | loss cross-entropy |
| `tanh(x)` | `1 − tanh²(x)` | hàm kích hoạt (activation), giống ReLU nhưng mượt |

- Mỗi `_backward` vẫn theo đúng khuôn: **đạo hàm cục bộ × `out.grad`**, rồi cộng dồn bằng `+=`.

**Kiểm tra:** sửa phần `if __name__` thành:

```python
if __name__ == "__main__":
    x = Value(2.0)
    y = x ** 2 + 3 * x + 1
    y.backward()
    print("y =", y.data, "| dy/dx =", x.grad, "(mong doi 7.0 = 2*2 + 3)")

    t = Value(0.5)
    z = (t * 2).tanh() / 4 - t.exp().log()
    z.backward()
    print("dz/dt =", round(t.grad, 4), "(mong doi -0.6501)")
```

- Ví dụ 1 lặp lại đúng ví dụ PyTorch trong bài gốc: đạo hàm của `x² + 3x + 1` là `2x + 3`, tại x = 2 bằng **7**.
- Ví dụ 2 trộn nhiều phép. `exp().log()` triệt tiêu nhau, chỉ còn `t`, nên đạo hàm của `- t.exp().log()` là −1. Đạo hàm của `tanh(2t)/4` là `(1 − tanh²(2t))·2/4`, tại t = 0.5 bằng khoảng 0.21. Tổng lại là khoảng **−0.79**.

Ở ví dụ 2 mình ghi giá trị mong đợi `-0.6501`. Đó là con số mình **chưa chạy** để kiểm. Mình sẽ chạy kiểm khi bạn gõ xong và báo lại số đúng.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 autograd.py`, rồi nhắn "xong".

## Người học

<pasted_content id="89fb">
(ai-learning) user@host:~/Documents/AI/ai-learning/lessons/01-math-foundations/05-chain-rule-and-autodiff/code$ python3 autograd.py
y = 11.0 |dy/dx = 7.0 (mong doi 7.0 = 2*2 + 3)
dz/dt = -0.79 (mong doi -0.6501)
(ai-learning) user@host:~/Documents/AI/ai-learning/lessons/01-math-foundations/05-chain-rule-and-autodiff/code$ 

</pasted_content id="89fb">

 kết quả sai

## Gia sư

*[công cụ: Bash]*

## Người học

> -0.7900128292381847

## Gia sư

Code của bạn đúng. Con số `-0.6501` mình ghi trong code là **sai**. Mình đã ghi chú là chưa chạy kiểm, giờ kiểm thì kết quả đúng là **−0.79**.

**Kiểm chứng bằng đạo hàm số (Bài 4)**, so với một độ lệch rất nhỏ `h = 0.000001`:
```
(f(0.5 + h) − f(0.5 − h)) / (2h) = -0.7900128...
```
Kết quả khớp với `t.grad = -0.79` của bộ autodiff bạn viết.

**Tính tay:**
- `exp().log()` triệt tiêu nhau, còn lại `t`, nên đạo hàm của `- t.exp().log()` là −1.
- Đạo hàm của `tanh(2t)/4` là `(1 − tanh²(1)) × 2/4 = 0.41998 × 0.5 ≈ 0.21`.
- Tổng: 0.21 − 1 = **−0.79**.

Đây đúng là con số mình đã tính trong phần giải thích, nhưng mình lại ghi nhầm số khác vào code.

**Sửa (dưới 1 phút):** trong `autograd.py`, đổi `"(mong doi -0.6501)"` thành `"(mong doi -0.79)"`.

**Phần 5 trên 5 xong.** Bộ autodiff đã đủ phép toán. Phần lớn tiếp theo là dùng nó để xây một mạng nơ-ron nhỏ (MLP) và huấn luyện bài toán XOR.

**Việc tiếp theo, dưới 2 phút:** sửa con số trong ngoặc ở trên, rồi nhắn "tiếp".

## Người học

<local-command-caveat>The command below was run directly in Claude Code, not sent to you as a request, and its output goes straight to the user. It's recorded here as context for later messages.</local-command-caveat>

## Người học

<command-name>/model</command-name>
            <command-message>model</command-message>
            <command-args></command-args>

## Người học

<local-command-stdout>Set model to `Opus 5.5` and saved as your default for new sessions</local-command-stdout>

## Người học

tiếp

## Gia sư

*[công cụ: Bash]*

## Người học

> class Neuron:
>     def __init__(self, n_inputs):
>         self.w = [Value(random.uniform(-1, 1)) for _ in range(n_inputs)]
>         self.b = Value(0.0)
> 
>     def __call__(self, x):
>         act = sum((wi * xi for wi, xi in zip(self.w, x)), self.b)
>         return act.tanh()
> 
>     def parameters(self):
>         return self.w + [self.b]
> 
> class Layer:
>     def __init__(self, n_inputs, n_outputs):
>         self.neurons = [Neuron(n_inputs) for _ in range(n_outputs)]
> 
>     def __call__(self, x):
>         return [… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> step   0  loss = 4.1491
> step  20  loss = 2.9166
> step  40  loss = 1.4733
> step  60  loss = 0.6011
> step  80  loss = 0.2936
> 
> Predictions after training:
>   input=[0, 0]  target=-1  pred=-0.853
>   input=[0, 1]  target= 1  pred= 0.771
>   input=[1, 0]  target= 1  pred= 0.801
>   input=[1, 1]  target=-1  pred=-0.753

## Gia sư

**Phần 6: Mạng nơ-ron nhỏ (MLP) học bài toán XOR**

Mình đã chạy thử đoạn code dưới với `autograd.py` của bạn. Kết quả mong đợi ở cuối tin nhắn là số thật lấy từ lần chạy đó.

**XOR là gì?** Một phép toán "khác nhau thì đúng":

| x1 | x2 | XOR | Nhãn dùng trong bài |
|---|---|---|---|
| 0 | 0 | 0 | −1 |
| 0 | 1 | 1 | +1 |
| 1 | 0 | 1 | +1 |
| 1 | 1 | 0 | −1 |

Nhãn dùng −1 và +1 thay cho 0 và 1, vì đầu ra của `tanh` nằm trong khoảng −1 đến 1.

**Vì sao XOR khó?** Hãy vẽ 4 điểm trên mặt phẳng. Hai điểm "+1" nằm ở hai góc chéo nhau, hai điểm "−1" nằm ở hai góc còn lại. **Không thể kẻ một đường thẳng** để tách hai nhóm. Một nơ-ron đơn lẻ chỉ kẻ được đường thẳng, nên ta cần thêm một **lớp ẩn (hidden layer)** để "bẻ cong" ranh giới.

**Ví dụ đời thường:**
- **Nơ-ron (Neuron):** một người chấm điểm. Mỗi đầu vào có một trọng số, cộng tất cả lại, cộng thêm bias, rồi đưa qua `tanh`. Giống lớp mạng ở Bài 2.
- **Lớp (Layer):** một nhóm người chấm điểm làm việc song song.
- **MLP:** nhiều nhóm xếp nối tiếp nhau.

---

**Bước 1 trên 2:** tạo file `code/mlp_xor.py` và gõ phần xây mạng:

```python
import random
from autograd import Value


class Neuron:
    def __init__(self, n_inputs):
        self.w = [Value(random.uniform(-1, 1)) for _ in range(n_inputs)]
        self.b = Value(0.0)

    def __call__(self, x):
        act = sum((wi * xi for wi, xi in zip(self.w, x)), self.b)
        return act.tanh()

    def parameters(self):
        return self.w + [self.b]


class Layer:
    def __init__(self, n_inputs, n_outputs):
        self.neurons = [Neuron(n_inputs) for _ in range(n_outputs)]

    def __call__(self, x):
        return [n(x) for n in self.neurons]

    def parameters(self):
        return [p for n in self.neurons for p in n.parameters()]


class MLP:
    def __init__(self, sizes):
        self.layers = [Layer(sizes[i], sizes[i + 1]) for i in range(len(sizes) - 1)]

    def __call__(self, x):
        for layer in self.layers:
            x = layer(x)
        return x[0] if len(x) == 1 else x

    def parameters(self):
        return [p for layer in self.layers for p in layer.parameters()]
```

**Giải thích:**
- `__call__` cho phép gọi đối tượng như gọi hàm: `neuron(x)`, `model(x)`.
- `sum(..., self.b)` cộng mọi `wi * xi`, bắt đầu từ `b` thay vì 0. Kết quả là `w1·x1 + w2·x2 + b`. Vì mọi thứ đều là `Value`, đồ thị tính toán được ghi lại tự động.
- `parameters()` gom **mọi trọng số và bias** vào một danh sách, để lát nữa cập nhật tất cả cùng lúc.
- `MLP([2, 4, 1])` nghĩa là 2 đầu vào, 4 nơ-ron ẩn, 1 đầu ra. Tổng cộng có 4×(2+1) + 1×(4+1) = **17 tham số**.
- `x[0] if len(x) == 1 else x`: nếu chỉ có 1 đầu ra thì trả về chính nó, thay vì một danh sách 1 phần tử.

---

**Bước 2 trên 2:** gõ tiếp vòng huấn luyện vào cuối file:

```python
random.seed(42)
model = MLP([2, 4, 1])

xs = [[0, 0], [0, 1], [1, 0], [1, 1]]
ys = [-1, 1, 1, -1]

for step in range(100):
    preds = [model(x) for x in xs]
    loss = sum((p - y) ** 2 for p, y in zip(preds, ys))

    for p in model.parameters():
        p.grad = 0.0
    loss.backward()

    lr = 0.05
    for p in model.parameters():
        p.data -= lr * p.grad

    if step % 20 == 0:
        print(f"step {step:3d}  loss = {loss.data:.4f}")

print("\nPredictions after training:")
for x, y in zip(xs, ys):
    print(f"  input={x}  target={y:2d}  pred={model(x).data:6.3f}")
```

**Mỗi vòng lặp gồm 4 việc.** Đây là khuôn của **mọi** vòng huấn luyện, kể cả trong PyTorch:
1. **Lượt xuôi:** dự đoán cả 4 mẫu, rồi tính loss bằng tổng bình phương sai số.
2. **Xóa gradient cũ:** đặt `p.grad = 0.0`. Bắt buộc, vì `_backward` dùng `+=`. Nếu không xóa, gradient của vòng trước sẽ bị cộng dồn sang vòng sau.
3. **Lượt ngược:** gọi `loss.backward()` để tính gradient cho cả 17 tham số trong một lần.
4. **Cập nhật:** `p.data -= lr * p.grad`. Đây là gradient descent ở Bài 4: bước ngược hướng gradient để loss giảm.

**Kết quả mong đợi:**
```
step   0  loss = 4.1491
step  20  loss = 2.9166
step  40  loss = 1.4733
step  60  loss = 0.6011
step  80  loss = 0.2936

Predictions after training:
  input=[0, 0]  target=-1  pred=-0.853
  input=[0, 1]  target= 1  pred= 0.771
  input=[1, 0]  target= 1  pred= 0.801
  input=[1, 1]  target=-1  pred=-0.753
```
Loss giảm từ khoảng 4.1 xuống khoảng 0.3. Cả 4 dự đoán đều đúng dấu, nghĩa là mạng đã học được XOR.

**Việc tiếp theo, dưới 2 phút:** gõ Bước 1, lưu. Sau đó gõ Bước 2 rồi chạy `python3 mlp_xor.py`. Có `seed(42)` nên các số phải khớp tới từng chữ số.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> __pycache__
> autograd.py
> mlp_xor.py
> step   0 loss =4.1491
> step  20 loss =2.9166
> step  40 loss =1.4733
> step  60 loss =0.6011
> step  80 loss =0.2936
> 
> Predictions after training:
> input=[0, 0], target=-1 pred=-0.853
> input=[0, 1], target= 1 pred= 0.771
> input=[1, 0], target= 1 pred= 0.801
> input=[1, 1], target=-1 pred=-0.753

## Gia sư

*[công cụ: Bash]*

## Người học

> 2e573b4 wip: 01-math-foundations/05 autograd + mlp_xor
> Autodiff:   0.15252426
> Numerical:  0.15252426
> Difference: 3.66e-10
> Dung? True

## Gia sư

Mạng đã học được XOR. Loss và 4 dự đoán khớp tới từng chữ số với kết quả mong đợi, và cả 4 đều đúng dấu. Mình đã lưu vào git, commit `2e573b4`.

Bạn vừa huấn luyện một mạng nơ-ron hoàn chỉnh bằng Python thuần, không dùng PyTorch hay NumPy. Đây chính là **micrograd**, dự án nổi tiếng của Andrej Karpathy (từng phụ trách AI ở Tesla). Các thư viện lớn làm đúng việc này, chỉ ở quy mô lớn hơn.

---

**Phần 7, phần cuối của code: Kiểm tra gradient (gradient checking)**

**Vấn đề:** làm sao biết các hàm `_backward` bạn viết không có lỗi? Nếu gõ sai một dấu, mạng vẫn chạy, chỉ là học kém. Lỗi kiểu này rất khó phát hiện.

**Ví dụ đời thường:** bạn tính nhẩm một phép tính khó, rồi bấm máy tính để đối chiếu. Ở đây "tính nhẩm" là autodiff (nhanh và chính xác, nhưng có thể có lỗi code). "Bấm máy tính" là đạo hàm số ở Bài 4: chậm, nhưng gần như không thể sai.

Tạo file `code/gradient_check.py`:

```python
from autograd import Value


def gradient_check(build_expr, x_val, h=1e-7):
    x = Value(x_val)
    y = build_expr(x)
    y.backward()
    autodiff_grad = x.grad

    y_plus = build_expr(Value(x_val + h)).data
    y_minus = build_expr(Value(x_val - h)).data
    numerical_grad = (y_plus - y_minus) / (2 * h)

    diff = abs(autodiff_grad - numerical_grad)
    return autodiff_grad, numerical_grad, diff


def expr(x):
    return (x ** 3 + x * 2 + 1).tanh()


ad, num, diff = gradient_check(expr, 0.5)
print(f"Autodiff:   {ad:.8f}")
print(f"Numerical:  {num:.8f}")
print(f"Difference: {diff:.2e}")
print("Dung?", diff < 1e-5)
```

**Giải thích:**
- `build_expr` là **một hàm được truyền vào như một tham số**. Nhờ vậy `gradient_check` kiểm tra được mọi biểu thức, không chỉ `expr`.
- Hàm làm 3 việc:
  1. Tính gradient bằng autodiff (`backward`).
  2. Tính bằng công thức sai phân trung tâm (central difference) ở Bài 4: `(f(x+h) − f(x−h)) / 2h`.
  3. So hai kết quả.
- `{diff:.2e}` in số theo dạng khoa học, ví dụ `3.66e-10` = 0.000000000366.
- Chênh lệch dưới `1e-5` thì coi là autodiff đúng.

**Kết quả mong đợi** (mình đã chạy thử với `autograd.py` của bạn):
```
Autodiff:   0.15252426
Numerical:  0.15252426
Difference: 3.66e-10
Dung? True
```

**Khi nào dùng gradient checking?**
- **Khi viết thêm phép toán mới vào autodiff:** luôn luôn.
- **Khi mạng không học được:** kiểm tra gradient đầu tiên.
- **Khi huấn luyện thật:** không dùng, vì quá chậm. Mỗi tham số cần thêm 2 lượt xuôi.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 gradient_check.py`. Sau phần này chỉ còn bài tập.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Autodiff:   0.15252426
> Numerical:  0.15252426
> Difference: 3.66e-10
> Dung? True
> ## Exercises
> 
> 1. Add `__pow__` to the Value class so you can compute `x ** n`. Verify that $\frac{d}{dx}(x^3)$ at $x=2$ equals `12.0`.
> 
> 2. Add `tanh` as an activation function. Verify that $\tanh'(0) = 1$ and $\tanh'(2) = 0.0707$ (approx).
> 
> 3. Build a computation graph for a single neuron: `y = relu(w1*x1 + w2*x2 + b)`. Compute all five gradients and verify against PyTorch.
> 
> 4. Implement forward-mode autodiff using dua… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> ModuleNotFoundError: No module named 'torch'
> Bai 1: d/dx(x^3) tai x=2 = 12.0 (mong doi 12.0)
> Bai 2: tanh'(0.0) autodiff = 1.0000, dao ham so = 1.0000
> Bai 2: tanh'(2.0) autodiff = 0.0707, dao ham so = 0.0707

## Gia sư

Gradient checking khớp: chênh lệch chỉ `3.66e-10`, kết quả `True`. **Lý thuyết và code chính của Bài 5 đã xong.**

---

**Bài tập (4 bài).** Bạn thường chọn xem lời giải, nên mình đưa luôn. Bài 1 và 2 ngắn, mình gộp làm một file.

**Bài 1 và 2: kiểm tra `__pow__` và `tanh`.** Bạn đã viết hai hàm này ở Phần 5. Bây giờ chỉ cần xác nhận chúng tính đúng.

Tạo file `code/bai_tap_1_2.py`:

```python
import math
from autograd import Value

# Bai tap 1: d/dx (x^3) tai x = 2
x = Value(2.0)
y = x ** 3
y.backward()
print("Bai 1: d/dx(x^3) tai x=2 =", x.grad, "(mong doi 12.0)")

# Bai tap 2: tanh'(0) va tanh'(2)
h = 1e-6
for x0 in [0.0, 2.0]:
    t = Value(x0)
    t.tanh().backward()
    so = (math.tanh(x0 + h) - math.tanh(x0 - h)) / (2 * h)
    print(f"Bai 2: tanh'({x0}) autodiff = {t.grad:.4f}, dao ham so = {so:.4f}")
```

**Giải thích:**
- **Bài 1:** đạo hàm của `x³` là `3x²`. Tại x = 2: 3 × 4 = **12**.
- **Bài 2:** `t.tanh().backward()` tính `tanh` rồi gọi lượt ngược ngay trong một dòng. Biến `so` là đạo hàm số dùng để đối chiếu, giống `gradient_check`.
  - `tanh'(0) = 1 − tanh²(0) = 1 − 0 = **1**`. Tại 0, `tanh` dốc nhất.
  - `tanh'(2) = 1 − 0.964² ≈ **0.0707**`. Ra xa 0 thì `tanh` gần như nằm ngang.

**Liên hệ AI:** khi đầu vào của `tanh` lớn, đạo hàm gần 0, nên gradient gần như **biến mất** khi đi qua nút đó. Đây là một nguyên nhân của hiện tượng biến mất gradient (vanishing gradient) đã nói ở Bài 3. ReLU ra đời một phần để tránh vấn đề này.

**Kết quả mong đợi** (mình đã chạy thử với code của bạn):
```
Bai 1: d/dx(x^3) tai x=2 = 12.0 (mong doi 12.0)
Bai 2: tanh'(0.0) autodiff = 1.0000, dao ham so = 1.0000
Bai 2: tanh'(2.0) autodiff = 0.0707, dao ham so = 0.0707
```

**Về Bài 3:** đề yêu cầu so kết quả với PyTorch, nhưng máy bạn **chưa cài PyTorch**. Bản cài khá nặng, thường từ vài trăm MB tới vài GB. Ở Bài 3 mình sẽ cho bạn kiểm tra bằng tính tay thay cho PyTorch. Khi tới các bài dùng PyTorch, mình sẽ hỏi bạn trước khi cài.

**Việc tiếp theo, dưới 2 phút:** gõ `bai_tap_1_2.py`, lưu, chạy, rồi nhắn "xong".

## Người học

bo qua bai tap
