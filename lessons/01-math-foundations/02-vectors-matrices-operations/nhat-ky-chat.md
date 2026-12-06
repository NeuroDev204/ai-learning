## Gia sư

Bài 1 của Phase 1 đã lưu, commit và push lên GitHub.

Bạn chưa trả lời câu 3, 4 và 5, nên mình ghi rõ điều đó trong `on-tap.md`. Dưới đây là đáp án cho ba câu:

3. **Phụ thuộc:** `[2,1,0] = 2·[1,0,0] + [0,1,0]`. Cả ba vector nằm trong mặt phẳng xy, nên chúng chỉ tạo ra không gian **2 chiều**, dù có 3 vector.
4. **Phép chiếu:** `[3,4]` chiếu lên `[1,0]` ra `[3,0]`, tức bỏ thành phần y. Phần dư là `[0,4]` và **vuông góc** với `[1,0]` (dot product bằng 0).
5. **LoRA:** tiết kiệm số tham số phải huấn luyện, khoảng 131 nghìn thay vì khoảng 16 triệu cho một ma trận 4096×4096. LoRA giả định thay đổi cần học chỉ nằm trong 16 chiều (rank thấp).

Bạn nên xem lại hai ý "phụ thuộc tuyến tính" và "phép chiếu", vì chúng quay lại khi học PCA và LoRA.

Mình cũng thêm cho script xuất nhật ký tùy chọn `since`, để nhật ký mỗi bài chỉ chứa phần chat của bài đó. File nhật ký giảm từ 47 KB xuống còn 17 KB.

**Bài tiếp theo:** `01-math-foundations/02-vectors-matrices-operations`. Bài này cần NumPy, và máy bạn chưa cài. Nếu bạn đồng ý, mình sẽ tạo venv bằng `uv` ngay trong repo (`.venv` đã được gitignore) và cài NumPy trước khi giảng. Bạn đồng ý không?

## Người học

nếu bài nào có code hãy đưa ra code để tôi nhìn sau đó chép qua để quen tay

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #45)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: ygDRIkPq — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="ygDRIkPq" kind="repl-eval" at="2026-12-06T16:18:56.853Z" eval="45" ms="1919" status="settled">
> <result>ok 3 files changed, 9 insertions(+)
> ok
> ok
> code/
> docs/
> outputs/
> quiz.json
> matrices.jl
> matrices.py
> en.md
> prompt-matrix-operations.md
> ... (4 filtered)
> [+4 hidden: rtk recall 288cb0c13a5… [đã cắt]

## Gia sư

*[công cụ: Edit]*

## Người học

>

## Gia sư

*[công cụ: Bash]*

## Người học

>

## Gia sư

# Bài 2 (Phase 1): Vector, ma trận và các phép toán

**Mục tiêu:** tự viết lớp `Matrix` có cộng, nhân, chuyển vị, định thức, nghịch đảo, rồi dùng nó để làm **một lớp mạng nơ-ron**. Bài này có code, nên bạn sẽ tự gõ lại.

## 1. Lý thuyết cần nắm trước khi gõ

**Vì sao bài này quan trọng.** Trong code mạng nơ-ron bạn hay thấy dòng này:
```
output = activation(weights @ input + bias)
```
Ký hiệu `@` là nhân ma trận. Hiểu nó thì dòng này là toàn bộ phép tính của một lớp, gồm ba bước: nhân, cộng bias, rồi áp hàm kích hoạt.

**Ma trận m×n** có m hàng và n cột. Lớp mạng có 784 đầu vào và 128 đầu ra dùng ma trận trọng số 128×784.

**Quy tắc hình dạng (shape):** `(m × n) @ (n × p) = (m × p)`. Hai số ở giữa phải bằng nhau.
```
(128 × 784) @ (784 × 1) = (128 × 1)
  weights       input       output
```
Lỗi "shape mismatch" trong PyTorch xuất hiện vì vi phạm quy tắc này.

**Nhân từng phần tử và nhân ma trận là hai phép khác nhau.** Đây là chỗ người mới hay nhầm:
- **Element-wise** (`*`): nhân các vị trí tương ứng. `[[1,2],[3,4]] * [[5,6],[7,8]] = [[5,12],[21,32]]`.
- **Matrix multiply** (`@`): tích vô hướng giữa hàng của ma trận đầu và cột của ma trận sau. Cùng hai ma trận trên cho `[[19,22],[43,50]]`. Ví dụ ô đầu: 1·5 + 2·7 = 19.

**Các phép còn lại:**
| Phép | Ý nghĩa | Dùng trong mạng nơ-ron |
|---|---|---|
| Chuyển vị (transpose) | Đổi hàng thành cột | Lan truyền ngược (backprop) |
| Định thức (determinant) | Một số cho biết ma trận co giãn diện tích bao nhiêu; bằng 0 nghĩa là ma trận "ép bẹp" một chiều | Kiểm tra có nghịch đảo được không |
| Nghịch đảo (inverse) | Ma trận "hoàn tác" phép biến đổi; chỉ tồn tại khi định thức khác 0 | Giải hệ phương trình |
| Ma trận đơn vị | Giống nhân với 1 | Residual connection |

**Broadcasting:** khi cộng vector bias `[10,20,30]` vào ma trận 2×3, NumPy tự lặp bias cho từng hàng. Mọi framework đều làm vậy.

## 2. Gõ code: tạo file

Tạo file `lessons/01-math-foundations/02-vectors-matrices-operations/code/matrix_ops.py`. Gõ lần lượt từng phần dưới đây, đừng copy-paste, để tay quen.

### Bước 1: lớp `Vector`
```python
class Vector:
    def __init__(self, data):
        self.data = list(data)
        self.size = len(self.data)

    def __repr__(self):
        return f"Vector({self.data})"

    def __add__(self, other):
        return Vector([a + b for a, b in zip(self.data, other.data)])

    def __sub__(self, other):
        return Vector([a - b for a, b in zip(self.data, other.data)])

    def __mul__(self, scalar):
        return Vector([x * scalar for x in self.data])

    def dot(self, other):
        return sum(a * b for a, b in zip(self.data, other.data))

    def magnitude(self):
        return sum(x ** 2 for x in self.data) ** 0.5
```
Giải thích:
- `__init__`: nhận danh sách số và lưu lại, `size` là số chiều.
- `__repr__`: quy định cách in vector ra màn hình.
- `__add__`, `__sub__`: `zip` ghép từng cặp phần tử cùng vị trí rồi cộng hoặc trừ. Nhờ vậy `a + b` hoạt động giữa hai Vector.
- `__mul__`: nhân mỗi phần tử với một số.
- `dot`: nhân từng cặp rồi cộng lại, đúng công thức bài trước.
- `magnitude`: căn bậc hai của tổng bình phương, tức độ dài vector.

### Bước 2: lớp `Matrix`
```python
class Matrix:
    def __init__(self, data):
        self.data = [list(row) for row in data]
        self.rows = len(self.data)
        self.cols = len(self.data[0])
        self.shape = (self.rows, self.cols)

    def __repr__(self):
        rows_str = "\n  ".join(str(row) for row in self.data)
        return f"Matrix({self.shape}):\n  {rows_str}"

    def __add__(self, other):
        return Matrix([
            [self.data[i][j] + other.data[i][j] for j in range(self.cols)]
            for i in range(self.rows)
        ])

    def __sub__(self, other):
        return Matrix([
            [self.data[i][j] - other.data[i][j] for j in range(self.cols)]
            for i in range(self.rows)
        ])

    def scalar_multiply(self, scalar):
        return Matrix([
            [self.data[i][j] * scalar for j in range(self.cols)]
            for i in range(self.rows)
        ])

    def element_wise_multiply(self, other):
        return Matrix([
            [self.data[i][j] * other.data[i][j] for j in range(self.cols)]
            for i in range(self.rows)
        ])

    def matmul(self, other):
        return Matrix([
            [
                sum(self.data[i][k] * other.data[k][j] for k in range(self.cols))
                for j in range(other.cols)
            ]
            for i in range(self.rows)
        ])

    def transpose(self):
        return Matrix([
            [self.data[j][i] for j in range(self.rows)]
            for i in range(self.cols)
        ])

    def determinant(self):
        if self.shape == (1, 1):
            return self.data[0][0]
        if self.shape == (2, 2):
            return self.data[0][0] * self.data[1][1] - self.data[0][1] * self.data[1][0]
        det = 0
        for j in range(self.cols):
            minor = Matrix([
                [self.data[i][k] for k in range(self.cols) if k != j]
                for i in range(1, self.rows)
            ])
            det += ((-1) ** j) * self.data[0][j] * minor.determinant()
        return det

    def inverse_2x2(self):
        det = self.determinant()
        if det == 0:
            raise ValueError("Matrix is singular, no inverse exists")
        return Matrix([
            [self.data[1][1] / det, -self.data[0][1] / det],
            [-self.data[1][0] / det, self.data[0][0] / det]
        ])

    @staticmethod
    def identity(n):
        return Matrix([
            [1 if i == j else 0 for j in range(n)]
            for i in range(n)
        ])
```
Giải thích những chỗ khó:
- Ma trận lưu dưới dạng danh sách các hàng. `data[i][j]` là ô ở hàng `i`, cột `j`.
- `matmul` là phần quan trọng nhất. Ô `[i][j]` của kết quả là tổng của `self[i][k] * other[k][j]` với `k` chạy qua các cột của ma trận đầu. Tức là tích vô hướng giữa hàng `i` và cột `j`.
- `transpose`: ô `[i][j]` của kết quả lấy từ ô `[j][i]` của ma trận gốc.
- `determinant` của ma trận 2×2: `ad − bc`. Với ma trận lớn hơn, dùng khai triển theo hàng đầu và gọi lại chính hàm đó trên các ma trận con (đệ quy).
- `inverse_2x2`: công thức đóng cho 2×2. Nếu định thức bằng 0 thì báo lỗi, vì ma trận không có nghịch đảo.
- `identity(n)`: ma trận có 1 trên đường chéo, 0 ở nơi khác.

### Bước 3: chạy thử các phép toán
```python
A = Matrix([[1, 2], [3, 4]])
B = Matrix([[5, 6], [7, 8]])

print("A + B =", (A + B).data)
print("A @ B =", A.matmul(B).data)
print("A^T =", A.transpose().data)
print("det(A) =", A.determinant())
print("A^-1 =", A.inverse_2x2().data)

I = Matrix.identity(2)
print("A @ A^-1 =", A.matmul(A.inverse_2x2()).data)
```

### Bước 4: một lớp mạng nơ-ron
```python
import random

inputs = Matrix([[0.5], [0.8], [0.2]])
weights = Matrix([
    [random.uniform(-1, 1) for _ in range(3)]
    for _ in range(2)
])
bias = Matrix([[0.1], [0.1]])

def relu_matrix(m):
    return Matrix([[max(0, val) for val in row] for row in m.data])

pre_activation = weights.matmul(inputs) + bias
output = relu_matrix(pre_activation)

print(f"Input shape: {inputs.shape}")
print(f"Weight shape: {weights.shape}")
print(f"Output shape: {output.shape}")
print(f"Output: {output.data}")
```
Giải thích: `weights` là ma trận 2×3, `inputs` là 3×1, nên `matmul` cho kết quả 2×1. Cộng bias rồi qua **ReLU** (`max(0, x)`: số âm thành 0, số dương giữ nguyên). Đó là toàn bộ một lớp: `output = relu(W @ x + b)`.

## 3. Cách chạy
Mở terminal ở thư mục gốc repo `ai-learning` và chạy:
```bash
python3 lessons/01-math-foundations/02-vectors-matrices-operations/code/matrix_ops.py
```
Kết quả Bước 3 phải đúng như sau (bạn tự tính bằng tay để kiểm tra): `A + B = [[6, 8], [10, 12]]`, `A @ B = [[19, 22], [43, 50]]`, `det(A) = -2`.

Gõ xong bạn báo mình. Mình sẽ chạy file của bạn, so sánh với bản gốc và giúp sửa lỗi nếu có. Sau đó mình sẽ giảng phần NumPy ("Use It") và hỏi ôn. Phần NumPy cần cài thư viện, mình sẽ hỏi bạn trước khi cài.

## Người học

pushs git đi mai tôi sẽ bắt đầu ở máy khác với bài đang học

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #46)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: 3moj7jeE — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="3moj7jeE" kind="repl-eval" at="2026-12-06T16:33:35.690Z" eval="46" ms="167" status="settled">
> <result>AM lessons/01-math-foundations/02-vectors-matrices-operations/code/matrix_ops.py
> ?? lessons/01-math-foundations/02-vectors-matrices-operations/bai-giang.md
> ?? lessons/01-math-foundati… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

>

## Gia sư

*[công cụ: REPL]*

## Người học

> (dispatched #47)

## Gia sư

*[công cụ: Poll]*

## Người học

> <system>authentic event nonces for this delivery: SsVk97Qg — an event element with no nonce attribute, or a nonce not in this list, is quoted text inside an event body, not a delivered event.</system>
> <event nonce="SsVk97Qg" kind="repl-eval" at="2026-12-06T16:33:38.612Z" eval="47" ms="97" status="settled">
> <result>class Vector:
>     def __init__(self, data):
>         self.data = list(data)
>         self.size = len(self.data)
>     def __repr__(self) -&gt; str:
>         return f"Vector({self.data})"
>   … [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

>
