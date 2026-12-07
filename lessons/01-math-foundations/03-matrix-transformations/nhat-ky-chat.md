## Gia sư

*[công cụ: Read]*

## Người học

> 1	# Matrix Transformations
> 2	
> 3	> A matrix is a machine that reshapes space. Learn what it does to every point, and you understand the whole transformation.
> 4	
> 5	**Type:** Build
> 6	**Languages:** Python, Julia
> 7	**Prerequisites:** Phase 1, Lessons 01-02 (Linear Algebra Intuition, Vectors & Matrices Operations)
> 8	**Time:** ~75 minutes
> 9	
> 10	## Learning Objectives
> 11	
> 12	- Construct rotation, scaling, shearing, and reflection matrices and apply them to 2D and 3D points
> 13	- Compose multiple transfo… [đã cắt]

## Gia sư

*[công cụ: Read]*

## Người học

> 160	    subgraph Path2["Scale (2, 0.5) then Rotate 90"]
> 161	        Q1["(1, 0)"] -->|"Scale"| Q2["(2, 0)"] -->|"Rotate 90"| Q3["(0, 2)"]
> 162	    end
> 163	```
> 164	
> 165	Composed: `R @ S = [[0, -0.5], [2, 0]]`
> 166	
> 167	Different results. Matrix multiplication is not commutative.
> 168	
> 169	### Eigenvalues and eigenvectors
> 170	
> 171	Most vectors change direction when a matrix hits them. Eigenvectors are special: the matrix only scales them, never rotates them. The scaling factor is the eigenvalue.
> 172	
> … [đã cắt]

## Gia sư

**Bài 3: Phép biến đổi ma trận (Matrix Transformations).** Bài này khoảng 75 phút. Mình đã tạo thư mục `lessons/01-math-foundations/03-matrix-transformations/`.

**Mục tiêu của bài (4 việc):**
1. Tạo các ma trận xoay (rotation), co giãn (scaling), nghiêng (shearing) và lật (reflection), rồi áp lên các điểm.
2. Ghép nhiều phép biến đổi lại với nhau (composition) và thấy rằng thứ tự làm thay đổi kết quả.
3. Tìm vector riêng (eigenvector) và trị riêng (eigenvalue) của ma trận 2×2.
4. Hiểu vì sao eigenvalue quan trọng trong AI: PCA, độ ổn định của mạng RNN.

---

**Phần 1 trên 5: Ma trận là một cỗ máy biến dạng không gian**

**Ví dụ đời thường:** bạn vẽ hình lên một tấm cao su có kẻ ô vuông. Kéo giãn, xoay hoặc vặn nghiêng tấm cao su thì mọi hình vẽ trên đó biến dạng theo. Ma trận 2×2 chính là "cách kéo" tấm cao su đó.

**Ý chính: chỉ cần biết 2 mũi tên gốc đi đâu.**
- Mũi tên gốc theo trục x là `e1 = [1, 0]`, theo trục y là `e2 = [0, 1]`. Đây gọi là vector cơ sở (basis vectors).
- **Cột 1** của ma trận là nơi `e1` đi tới, **cột 2** là nơi `e2` đi tới.
- Mọi điểm khác đều được ghép từ `e1` và `e2`, nên cũng đi theo. Ví dụ điểm `[2, 3]` = 2·e1 + 3·e2.

**Ví dụ:** `M = [[2, 0], [0, 3]]`
- Cột 1 là `[2, 0]`: mũi tên x bị kéo dài gấp 2.
- Cột 2 là `[0, 3]`: mũi tên y bị kéo dài gấp 3.
- Vậy điểm `[1, 1]` đi tới `[2, 3]`.

**Từ vựng:**

| Thuật ngữ | Nghĩa |
|---|---|
| linear transformation | phép biến đổi tuyến tính: giữ đường thẳng vẫn thẳng, gốc tọa độ đứng yên |
| basis vectors | vector cơ sở: các mũi tên gốc `[1,0]`, `[0,1]` |
| composition | ghép nhiều phép biến đổi liên tiếp |

**Câu hỏi kiểm tra, dưới 2 phút:** ma trận `[[0, -1], [1, 0]]` đưa `e1 = [1, 0]` tới đâu, và `e2 = [0, 1]` tới đâu? Bạn đoán nó làm gì với tấm cao su: xoay, kéo giãn hay lật?

## Người học

e1 tới [0,1], e2 tới [-1,0], xoay 90 độ

## Gia sư

Đúng cả ba ý. `e1` đi tới `[0, 1]` (cột 1), `e2` đi tới `[-1, 0]` (cột 2), và đây là phép xoay 90° ngược chiều kim đồng hồ. **Phần 1 trên 5 xong.**

---

**Phần 2 trên 5: Bốn loại biến đổi cơ bản**

**1. Xoay (rotation) một góc θ:**
```
R(θ) = [[cos θ, -sin θ],
        [sin θ,  cos θ]]
```

`cos` và `sin` là gì? Hãy tưởng tượng bạn đi trên một vòng tròn bán kính 1, xuất phát từ điểm `[1, 0]`, đi ngược chiều kim đồng hồ một góc θ. Vị trí mới của bạn là `[cos θ, sin θ]`. Nói cách khác, `cos` là tọa độ x và `sin` là tọa độ y.

Lấy θ = 90°: cos = 0 và sin = 1, nên `R = [[0, -1], [1, 0]]`, đúng ma trận bạn vừa đoán.

Phép xoay giữ nguyên khoảng cách và góc, chỉ quay hình.

**2. Co giãn (scaling):** `[[sx, 0], [0, sy]]` kéo trục x gấp `sx` lần và trục y gấp `sy` lần.
- Ví dụ `[[2, 0], [0, 0.5]]` đưa điểm `(2, 1)` tới `(4, 0.5)`.

**3. Nghiêng (shearing):** `[[1, k], [0, 1]]` giữ trục x đứng yên và làm trục y nghiêng đi. Điểm càng cao thì càng bị đẩy sang phải.
- Ví dụ đời thường: đẩy nghiêng một chồng sách. Cuốn dưới cùng đứng yên, cuốn càng ở trên càng lệch nhiều. Hình chữ nhật biến thành hình bình hành.
- Với k = 1: điểm `(0, 1)` đi tới `(1, 1)`.

**4. Lật (reflection), giống soi gương:**
- Lật qua trục y: `[[-1, 0], [0, 1]]`, đổi dấu x. Ví dụ `(2, 1)` đi tới `(-2, 1)`.
- Lật qua trục x: `[[1, 0], [0, -1]]`, đổi dấu y.

**Liên hệ với định thức (determinant) ở bài trước, tức hệ số nhân diện tích:**

| Biến đổi | det | Ý nghĩa |
|---|---|---|
| Xoay | 1 | diện tích giữ nguyên |
| Co giãn | sx · sy | diện tích nhân lên sx·sy lần |
| Nghiêng | 1 | hình bị méo nhưng diện tích không đổi |
| Lật | −1 | diện tích giữ nguyên nhưng hình bị lật mặt |

**Câu hỏi kiểm tra, dưới 2 phút:** ma trận `[[3, 0], [0, 3]]` thuộc loại nào? Một hình vuông diện tích 1 sẽ có diện tích bao nhiêu sau khi biến đổi?

## Người học

co giãn, diện tích thành 9

## Gia sư

Đúng. Đây là phép co giãn đều cả hai trục. det = 3 × 3 = 9, nên diện tích tăng gấp 9 lần. **Phần 2 trên 5 xong.**

---

**Phần 3 trên 5: Code các phép biến đổi**

Tạo file `lessons/01-math-foundations/03-matrix-transformations/code/transformations.py` và gõ đoạn dưới. Bài này dùng list thường thay vì lớp `Matrix`, giống bản gốc, để lát nữa so kết quả cho dễ.

```python
import math


def rotation_2d(theta):
    c, s = math.cos(theta), math.sin(theta)
    return [[c, -s], [s, c]]


def scaling_2d(sx, sy):
    return [[sx, 0], [0, sy]]


def shearing_2d(kx, ky):
    return [[1, kx], [ky, 1]]


def reflection_x():
    return [[1, 0], [0, -1]]


def reflection_y():
    return [[-1, 0], [0, 1]]


def mat_vec_mul(matrix, vector):
    return [
        sum(matrix[i][j] * vector[j] for j in range(len(vector)))
        for i in range(len(matrix))
    ]


def mat_mul(a, b):
    rows_a, cols_b = len(a), len(b[0])
    cols_a = len(a[0])
    return [
        [sum(a[i][k] * b[k][j] for k in range(cols_a)) for j in range(cols_b)]
        for i in range(rows_a)
    ]


point = [1.0, 0.0]
angle = math.pi / 4

rotated = mat_vec_mul(rotation_2d(angle), point)
print(f"Rotate (1,0) by 45 deg: ({rotated[0]:.4f}, {rotated[1]:.4f})")

scaled = mat_vec_mul(scaling_2d(2, 3), [1.0, 1.0])
print(f"Scale (1,1) by (2,3): ({scaled[0]:.1f}, {scaled[1]:.1f})")

sheared = mat_vec_mul(shearing_2d(1, 0), [1.0, 1.0])
print(f"Shear (1,1) kx=1: ({sheared[0]:.1f}, {sheared[1]:.1f})")

reflected = mat_vec_mul(reflection_y(), [2.0, 1.0])
print(f"Reflect (2,1) across y: ({reflected[0]:.1f}, {reflected[1]:.1f})")
```

**Giải thích:**
- `math.pi / 4` là góc 45° viết theo radian. Python đo góc bằng radian, với 180° = π (khoảng 3.14). Vậy 90° = `math.pi / 2`.
- `c, s = math.cos(theta), math.sin(theta)` gán hai giá trị cùng lúc, cho gọn.
- `shearing_2d(kx, ky)`: `kx` làm x lệch theo y, `ky` làm y lệch theo x. Đặt một trong hai bằng 0 để chỉ nghiêng theo một hướng.
- `mat_vec_mul` nhân ma trận với vector. Mỗi phần tử kết quả là tổng của (hàng `i` × vector). Đây là `matmul` của bài trước, áp cho một vector.
- `mat_mul` nhân hai ma trận, giống hệt `matmul` bạn đã viết ở bài trước.
- `f"{x:.4f}"` in số với 4 chữ số sau dấu phẩy.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, rồi chạy `python3 transformations.py` trong thư mục `code/`. **Đoán trước:** xoay `(1, 0)` một góc 45° thì ra điểm nào? Gợi ý: điểm đó nằm trên đường chéo, cách gốc tọa độ đúng 1.

## Người học

<pasted_content id="89fb">
(ai-learning) user@host:~/Documents/AI/ai-learning/lessons/01-math-foundations/03-matrix-transformations/code$ python3 transformations.py 
Rotate (1,0) by 45 deg: (0.7071, 0.7071)
Scale (1,1) by (2,3): (2.0, 3.0)
Shear (1,1) kx=1: (1.0, 0.0)
Reflect (2,1) across y: (-2.0, -1.0)
</pasted_content id="89fb">

## Gia sư

Hai dòng cuối sai: bóp nghiêng phải ra `(2.0, 1.0)` và lật phải ra `(-2.0, 1.0)`. Mình xem file.

## Gia sư

*[công cụ: Bash]*

## Người học

> 10:def shearing_2d(sx , sy):
> 11-    return [[sx, 0], [0, sy]]
> 12-
> --
> 16:def reflection_y():
> 17-    return [[-1, 0],[0, -1]]
> 18-
> 19:def mat_vec_mul(matrix, vector):
> 20-    return [
> 21-        sum(matrix[i][j] * vector[j] for j in range(len(vector)))
> 38:sheared = mat_vec_mul(shearing_2d(1, 0), [1.0, 1.0])
> 40:reflected = mat_vec_mul(reflection_y(), [2.0, 1.0])

## Gia sư

Hai dòng đầu đúng. Xoay 45° ra `(0.7071, 0.7071)`, nằm trên đường chéo, vì 0.7071² + 0.7071² ≈ 1. Phép co giãn cũng đúng. Hai dòng cuối sai, do hai lỗi gõ:

**Lỗi 1: dòng 10–11, `shearing_2d`.** Bạn gõ lại thân của `scaling_2d`:
```python
def shearing_2d(sx , sy):
    return [[sx, 0], [0, sy]]
```
**Nguyên nhân:** đây là ma trận co giãn. Với tham số `(1, 0)`, nó thành `[[1, 0], [0, 0]]` và ép y về 0, nên ra `(1.0, 0.0)`.
**Cách sửa:**
```python
def shearing_2d(kx, ky):
    return [[1, kx], [ky, 1]]
```
Số `1` nằm trên đường chéo, còn `kx`, `ky` nằm ở hai góc còn lại.

**Lỗi 2: dòng 17, `reflection_y`.** Bạn gõ `[0, -1]`. Ma trận này đổi dấu **cả x lẫn y**, tức là xoay 180°, không phải soi gương:
```python
    return [[-1, 0], [0, 1]]
```
Lật qua trục y thì chỉ đổi dấu x, còn y giữ nguyên.

**Việc tiếp theo, dưới 2 phút:** sửa 2 chỗ, lưu, chạy lại. Kết quả đúng là `Shear ... (2.0, 1.0)` và `Reflect ... (-2.0, 1.0)`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Rotate (1,0) by 45 deg: (0.7071, 0.7071)
> Scale (1,1) by (2,3): (2.0, 3.0)
> Shear (1,1) kx=1: (2.0, 1.0)
> Reflect (2,1) across y: (-2.0, 1.0)

## Gia sư

*[công cụ: Read]*

## Người học

> 286	### Step 2: Composition of transformations
> 287	
> 288	```python
> 289	R = rotation_2d(math.pi / 2)
> 290	S = scaling_2d(2, 0.5)
> 291	
> 292	rotate_then_scale = mat_mul(S, R)
> 293	scale_then_rotate = mat_mul(R, S)
> 294	
> 295	point = [1.0, 0.0]
> 296	result1 = mat_vec_mul(rotate_then_scale, point)
> 297	result2 = mat_vec_mul(scale_then_rotate, point)
> 298	
> 299	print(f"Rotate 90 then scale: ({result1[0]:.2f}, {result1[1]:.2f})")
> 300	print(f"Scale then rotate 90: ({result2[0]:.2f}, {result2[1]:.2f})")
> 301	print(… [đã cắt]

## Gia sư

Cả 4 dòng đều đúng. **Phần 3 trên 5 xong.**

---

**Phần 4 trên 5: Ghép biến đổi (composition), thứ tự quan trọng**

**Ví dụ đời thường:** "mặc áo rồi khoác áo khoác" khác với "khoác áo khoác rồi mặc áo". Cùng hai việc, đổi thứ tự thì kết quả khác hẳn.

**Quy tắc:** muốn làm phép `A` trước rồi phép `B` sau, ta nhân `B @ A @ điểm`. Hãy đọc **từ phải sang trái**: phép nằm sát điểm nhất được làm trước.

**Thử bằng tay** với điểm `(1, 0)`, `R` = xoay 90°, `S` = co giãn (2, 0.5):
- **Xoay trước, co giãn sau:** `(1, 0)` xoay thành `(0, 1)`, co giãn thành `(0, 0.5)`. Ma trận ghép là `S @ R`.
- **Co giãn trước, xoay sau:** `(1, 0)` co giãn thành `(2, 0)`, xoay thành `(0, 2)`. Ma trận ghép là `R @ S`.

Hai kết quả khác nhau, nên `S @ R ≠ R @ S`. Phép nhân ma trận **không giao hoán** (not commutative): khác với nhân số, nơi 2×3 = 3×2.

**Liên hệ AI:** một mạng nơ-ron nhiều lớp chính là ghép nhiều phép biến đổi: `W3 @ relu(W2 @ relu(W1 @ x))`. Đổi thứ tự các lớp là đổi cả mạng.

**Gõ tiếp vào cuối `transformations.py`:**

```python
R = rotation_2d(math.pi / 2)
S = scaling_2d(2, 0.5)

rotate_then_scale = mat_mul(S, R)
scale_then_rotate = mat_mul(R, S)

point = [1.0, 0.0]
result1 = mat_vec_mul(rotate_then_scale, point)
result2 = mat_vec_mul(scale_then_rotate, point)

print(f"Rotate 90 then scale: ({result1[0]:.2f}, {result1[1]:.2f})")
print(f"Scale then rotate 90: ({result2[0]:.2f}, {result2[1]:.2f})")
print(f"Same? {result1 == result2}")
```

- `mat_mul(S, R)` nghĩa là `S @ R`: xoay trước, co giãn sau, vì `R` nằm sát điểm hơn.
- `result1 == result2` so sánh hai danh sách và in `True` hoặc `False`.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy. **Đoán trước** hai dòng đầu sẽ in ra gì, dựa vào phần tính tay ở trên.

## Người học

<pasted_content id="89fb">
(ai-learning) user@host:~/Documents/AI/ai-learning/lessons/01-math-foundations/03-matrix-transformations/code$ python3 transformations.py 
Rotate (1,0) by 45 deg: (0.7071, 0.7071)
Scale (1,1) by (2,3): (2.0, 3.0)
Shear (1,1) kx=1: (2.0, 1.0)
Reflect (2,1) across y: (-2.0, 1.0)
Rotate 90 then scale: (0.00, 0.50)
Scale then rotate 90: (0.00, 2.00)
Same? False
</pasted_content id="89fb">

## Gia sư

*[công cụ: Bash]*

## Người học

> ### Step 3: Eigenvalues from scratch (2x2)
> 
> For a 2x2 matrix `[[a, b], [c, d]]`, eigenvalues solve the characteristic equation: $\lambda^2 - (a+d)\lambda + (ad - bc) = 0$.
> 
> ```python
> def eigenvalues_2x2(matrix):
>     a, b = matrix[0]
>     c, d = matrix[1]
>     trace = a + d
>     det = a * d - b * c
>     discriminant = trace ** 2 - 4 * det
>     if discriminant < 0:
>         real = trace / 2
>         imag = (-discriminant) ** 0.5 / 2
>         return (complex(real, imag), complex(real, -imag))
>     sqrt_disc… [đã cắt]

## Gia sư

Đúng như tính tay: `(0, 0.5)` khác `(0, 2)`, nên `Same? False`. **Phần 4 trên 5 xong.**

---

**Phần 5 trên 5: Vector riêng (eigenvector) và trị riêng (eigenvalue)**

Phần này là phần quan trọng nhất của bài, nên mình chia làm 2 bước nhỏ. Bước này chỉ có ý tưởng, chưa có code.

**Ví dụ đời thường:** bạn kéo giãn tấm cao su theo đường chéo. Hầu hết mũi tên vẽ trên tấm cao su vừa dài ra vừa **bị lệch hướng**. Nhưng có vài mũi tên đặc biệt **không đổi hướng**, chỉ dài ra hoặc ngắn lại. Đó là các vector riêng.

**Định nghĩa:**
```
A @ v = λ · v
```
- `v` là vector riêng (eigenvector): hướng "sống sót", ma trận không làm nó lệch đi.
- `λ` (đọc là "lambda") là trị riêng (eigenvalue): hệ số mà `v` bị kéo dài.
  - `λ = 3`: dài gấp 3.
  - `λ = 1`: giữ nguyên.
  - `λ = 0.5`: co lại một nửa.
  - `λ` âm: lật ngược chiều.

**Ví dụ:** `A = [[2, 1], [1, 2]]`
- Thử `v = [1, 1]`: `A @ v = [2+1, 1+2] = [3, 3] = 3 · [1, 1]`. Cùng hướng, dài gấp 3, vậy `λ = 3`.
- Thử `v = [1, -1]`: `A @ v = [2-1, 1-2] = [1, -1] = 1 · [1, -1]`. Giữ nguyên, vậy `λ = 1`.
- Thử `v = [1, 0]`: `A @ v = [2, 1]`. Hướng đã lệch, nên đây **không** phải vector riêng.

Ý nghĩa: ma trận `A` kéo không gian gấp 3 theo đường chéo `[1, 1]`, và giữ nguyên theo hướng `[1, -1]`.

**Vì sao AI cần thứ này?**
- **PCA (giảm chiều dữ liệu):** vector riêng chỉ ra các hướng mà dữ liệu trải rộng nhất. Trị riêng lớn nghĩa là hướng đó quan trọng.
- **Mạng RNN (mạng xử lý chuỗi):** cùng một ma trận được nhân lặp đi lặp lại nhiều lần.
  - Nếu `|λ| > 1`: giá trị phình to dần. Đây là bùng nổ gradient (exploding gradient).
  - Nếu `|λ| < 1`: giá trị teo dần về 0. Đây là biến mất gradient (vanishing gradient).
  - Ví dụ: nhân 1.1 hai mươi lần được khoảng 6.7, còn nhân 0.9 hai mươi lần được khoảng 0.12.

**Câu hỏi kiểm tra, dưới 2 phút:** với ma trận co giãn `S = [[2, 0], [0, 5]]`, hãy tìm 2 vector riêng và trị riêng của chúng. Gợi ý: nhớ lại phần 1, cột của ma trận cho biết `e1` và `e2` đi đâu.

## Người học

cứ bỏ qua phần câu hỏi đi

## Gia sư

*[công cụ: Write]*

## Người học

> PreToolUse:Write hook error: [Fact-Forcing Gate]
> 
> Before creating ~/.claude/projects/-home-neuro-Documents-AI-ai-learning/memory/learner-skips-check-questions.md, present these facts:
> 
> 1. Name the harness/loader that reads this file (Claude Code, Codex, Cursor, OpenCode, …) and when it loads it
> 2. Describe what agent behaviour changes as a result
> 3. Confirm no existing instruction, skill, or agent file already covers this (search the tree — Glob/Grep, or find/grep via Bash)
> 4. Quote the user's c… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Shell cwd was reset to ~/Documents/AI/ai-learning

## Gia sư

*[công cụ: Write]*

## Người học

> File created successfully at: ~/.claude/projects/-home-neuro-Documents-AI-ai-learning/memory/learner-skips-check-questions.md

## Gia sư

Đã ghi nhớ: từ giờ mình không hỏi câu kiểm tra nữa, chỉ nêu đáp án rồi đi tiếp. Lựa chọn này được lưu cho cả các phiên sau.

**Đáp án câu vừa rồi:** với `S = [[2, 0], [0, 5]]`, vector `[1, 0]` có trị riêng `λ = 2`, và `[0, 1]` có trị riêng `λ = 5`. Ma trận co giãn chỉ kéo dọc theo trục, nên chính các trục là vector riêng.

---

**Phần 5, bước 2: Code tìm trị riêng và vector riêng của ma trận 2×2**

**Công thức (phương trình đặc trưng, characteristic equation):** với `[[a, b], [c, d]]`, trị riêng `λ` là nghiệm của
```
λ² − (a + d)·λ + (a·d − b·c) = 0
```
- `a + d` gọi là **vết (trace)**: tổng đường chéo.
- `a·d − b·c` là **định thức (det)**, quen từ bài trước.
- Đây là phương trình bậc 2, giải bằng công thức nghiệm quen thuộc ở cấp 3: `λ = (trace ± √Δ) / 2`, với `Δ = trace² − 4·det`.

**Gõ vào cuối `transformations.py`:**

```python
def eigenvalues_2x2(matrix):
    a, b = matrix[0]
    c, d = matrix[1]
    trace = a + d
    det = a * d - b * c
    discriminant = trace ** 2 - 4 * det
    if discriminant < 0:
        real = trace / 2
        imag = (-discriminant) ** 0.5 / 2
        return (complex(real, imag), complex(real, -imag))
    sqrt_disc = discriminant ** 0.5
    return ((trace + sqrt_disc) / 2, (trace - sqrt_disc) / 2)


def eigenvector_2x2(matrix, eigenvalue):
    a, b = matrix[0]
    c, d = matrix[1]
    if abs(b) > 1e-10:
        v = [b, eigenvalue - a]
    elif abs(c) > 1e-10:
        v = [eigenvalue - d, c]
    else:
        if abs(a - eigenvalue) < 1e-10:
            v = [1, 0]
        else:
            v = [0, 1]
    mag = (v[0] ** 2 + v[1] ** 2) ** 0.5
    return [v[0] / mag, v[1] / mag]


A = [[2, 1], [1, 2]]
vals = eigenvalues_2x2(A)
print(f"Matrix: {A}")
print(f"Eigenvalues: {vals[0]:.4f}, {vals[1]:.4f}")

for val in vals:
    vec = eigenvector_2x2(A, val)
    result = mat_vec_mul(A, vec)
    scaled = [val * vec[0], val * vec[1]]
    print(f"  lambda={val:.1f}, v={[round(x, 4) for x in vec]}")
    print(f"    A@v = {[round(x, 4) for x in result]}")
    print(f"    l*v = {[round(x, 4) for x in scaled]}")
```

**Giải thích:**
- `discriminant` là Δ. Nếu Δ < 0 thì phương trình không có nghiệm thực, và trị riêng là **số phức** (`complex`).
  - Điều này xảy ra với phép xoay: xoay thì mọi mũi tên đều lệch hướng, nên không có vector riêng "thực" nào.
- `** 0.5` là căn bậc hai.
- `eigenvector_2x2`: khi biết `λ`, vector `[b, λ − a]` luôn thỏa `A @ v = λ·v`. Bạn có thể kiểm tra bằng cách thay vào.
  - Hai nhánh `elif` và `else` xử lý trường hợp `b = 0`, khi vector `[b, λ − a]` sẽ thành `[0, 0]` và vô dụng.
- `mag` là độ dài vector. Chia `v` cho `mag` để vector có độ dài 1, gọi là chuẩn hóa (normalize), giống `normalize` ở lớp `Vector` của bài trước.
- Vòng `for` cuối in `A @ v` và `λ · v` cạnh nhau. Hai dòng này phải bằng nhau, chứng minh định nghĩa đúng.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy. Hai cặp dòng `A@v` và `l*v` phải giống hệt nhau, với trị riêng `3` và `1`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Matrix: [[2, 1], [1, 2]]
> Eigenvalues: 3.0000, 1.0000
> lambda=3.0, v[0.7071, 0.7071]
> A@v =[2.1213, 2.1213]
> l*v =[2.1213, 2.1213]
> lambda=1.0, v[0.7071, -0.7071]
> A@v =[0.7071, -0.7071]
> l*v =[0.7071, -0.7071]

## Gia sư

*[công cụ: Bash]*

## Người học

> ```python
> import numpy as np
> 
> theta = np.pi / 4
> R = np.array([[np.cos(theta), -np.sin(theta)],
>               [np.sin(theta),  np.cos(theta)]])
> 
> point = np.array([1.0, 0.0])
> print(f"Rotate (1,0) by 45 deg: {R @ point}")
> 
> S = np.diag([2.0, 3.0])
> composed = S @ R
> print(f"Scale(2,3) after Rotate(45): {composed @ point}")
> 
> A = np.array([[2, 1], [1, 2]], dtype=float)
> eigenvalues, eigenvectors = np.linalg.eig(A)
> print(f"\nEigenvalues: {eigenvalues}")
> print(f"Eigenvectors (columns):\n{eigenvectors}")
> 
> f… [đã cắt]

## Gia sư

Kết quả đúng. Trị riêng là `3` và `1`, và với cả hai, `A@v` bằng `l*v`, tức là định nghĩa `A @ v = λ·v` đã được chứng minh bằng code. Vector `[0.7071, 0.7071]` chính là `[1, 1]` sau khi chuẩn hóa về độ dài 1.

Bản in thiếu dấu `=` sau `v` và thiếu thụt lề. Đó chỉ là cách trình bày, không ảnh hưởng kết quả.

**Phần 5 trên 5 xong. Lý thuyết và code chính của bài đã xong.**

---

**Phần cuối: định thức (determinant) và NumPy**

**Bước 1 trên 2: gõ tiếp vào cuối `transformations.py`.** Đoạn này kiểm chứng bảng định thức ở Phần 2:

```python
def det_2x2(matrix):
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


print(f"det(rotation 45) = {det_2x2(rotation_2d(math.pi / 4)):.4f}")
print(f"det(scale 2,3)   = {det_2x2(scaling_2d(2, 3)):.1f}")
print(f"det(shear kx=1)  = {det_2x2(shearing_2d(1, 0)):.1f}")
print(f"det(reflect y)   = {det_2x2(reflection_y()):.1f}")

singular = [[1, 2], [2, 4]]
print(f"det(singular)    = {det_2x2(singular):.1f}")
```

**Kết quả mong đợi:**

| Phép biến đổi | det | Ý nghĩa |
|---|---|---|
| Xoay | 1 | diện tích giữ nguyên |
| Co giãn | 6 | 2 × 3 |
| Nghiêng | 1 | méo hình nhưng diện tích không đổi |
| Lật | −1 | lật mặt |
| Suy biến | 0 | ép bẹp không gian thành đường thẳng |

**Bước 2 trên 2: tạo file mới `code/numpy_transforms.py`.** Đây là cùng các việc trên, nhưng viết bằng NumPy:

```python
import numpy as np

theta = np.pi / 4
R = np.array([[np.cos(theta), -np.sin(theta)],
              [np.sin(theta),  np.cos(theta)]])
point = np.array([1.0, 0.0])
print(f"Rotate (1,0) by 45 deg: {R @ point}")

A = np.array([[2, 1], [1, 2]], dtype=float)
eigenvalues, eigenvectors = np.linalg.eig(A)
print(f"Eigenvalues: {eigenvalues}")
print(f"Eigenvectors (columns):\n{eigenvectors}")

B = np.array([[3, 1], [0, 2]], dtype=float)
vals, V = np.linalg.eig(B)
D = np.diag(vals)
print(f"Original:\n{B}")
print(f"V @ D @ V^-1:\n{V @ D @ np.linalg.inv(V)}")
```

**Giải thích:**
- `np.linalg.eig(A)` trả về cùng lúc trị riêng và vector riêng. Hàm này làm đúng việc của `eigenvalues_2x2` và `eigenvector_2x2`, nhưng dùng được cho ma trận mọi cỡ.
- Vector riêng nằm theo **cột** của `eigenvectors`, không phải theo hàng.
- `np.diag(vals)` tạo ma trận đường chéo: các trị riêng nằm trên đường chéo, còn lại là 0.
- **Phân rã riêng (eigendecomposition):** `B = V @ D @ V⁻¹`. Đọc từ phải sang trái: chuyển sang "hệ trục vector riêng", co giãn theo từng trục bằng `D`, rồi chuyển về hệ trục cũ.
  - Mọi ma trận có đủ vector riêng độc lập đều chỉ là "co giãn, nhìn từ một góc khác".
  - Dòng in cuối phải ra lại đúng `B`.

**Việc tiếp theo, dưới 2 phút:** gõ Bước 1 vào `transformations.py` rồi chạy. Năm dòng `det` phải khớp với bảng trên.

## Người học

da xong

## Gia sư

*[công cụ: Bash]*

## Người học

> numpy_transforms.py
> transformations.py
> det(rotation 45) = 1.0000
> det(scale 2,3) = 6.0
> det(shear kx=1) = 1.0
> det(reflect y) = -1.0
> det(singular) = 0.0
> Rotate (1,0) by by 45 deg: [0.70710678 0.70710678]
> Eigenvalues: [3. 1.]
> Eigenvectors (columns):
>  [[ 0.70710678 -0.70710678]
>  [ 0.70710678  0.70710678]]
> Original:
> [[3. 1.]
>  [0. 2.]]
> V @ D @ V^-1:
> [[3. 1.]
>  [0. 2.]]

## Gia sư

*[công cụ: Bash]*

## Người học

> ddc7c6c wip: 01-math-foundations/03 code

## Gia sư

Cả hai file đều chạy đúng. Mình đã lưu vào git, commit `ddc7c6c`.
- 5 dòng `det` khớp bảng: 1, 6, 1, −1, 0.
- `V @ D @ V⁻¹` ra lại đúng ma trận `B` ban đầu.
- NumPy cũng ra trị riêng `3` và `1`, giống hàm bạn tự viết.

Có một điểm khác so với hàm tự viết. Với `λ = 1`, NumPy cho vector `[-0.707, 0.707]`, còn hàm của bạn cho `[0.707, -0.707]`. Hai vector này **ngược dấu nhưng nằm trên cùng một đường thẳng**, nên cả hai đều đúng. Nếu `v` là vector riêng thì `-v` (hay bất kỳ bội số nào của `v`) cũng là vector riêng với cùng `λ`.

Phần lý thuyết và code của Bài 3 đã xong. Còn lại 3 bài tập:
1. Áp phép xoay, co giãn và nghiêng lên một hình vuông đơn vị, rồi kiểm tra phép xoay giữ nguyên khoảng cách giữa các góc.
2. Tính tay trị riêng của `[[4, 2], [1, 3]]`, rồi so với hàm tự viết và với NumPy.
3. Ghép 3 phép biến đổi (xoay 30°, co giãn, nghiêng), áp lên 8 điểm nằm trên đường tròn, rồi kiểm tra định thức của ma trận ghép bằng tích các định thức thành phần.

**Việc tiếp theo, dưới 2 phút:** chọn **(a)** tự làm Bài 1, hoặc **(b)** xem lời giải.

## Người học

b

## Gia sư

*[công cụ: Bash]*

## Người học

> ===== BAI TAP 1 =====
> Xoay 45 [[0.0, 0.0], [0.7071, 0.7071], [0.0, 1.4142], [-0.7071, 0.7071]]
> Co gian (2, 0.5) [[0, 0.0], [2, 0.0], [2, 0.5], [0, 0.5]]
> Nghieng kx=1 [[0, 0], [1, 0], [2, 1], [1, 1]]
> Truoc: [1.0, 1.0, 1.0, 1.0, 1.4142, 1.4142]
> Sau  : [1.0, 1.0, 1.0, 1.0, 1.4142, 1.4142]
> Xoay giu khoang cach? True

## Gia sư

Đây là lời giải Bài tập 1. Mình đã chạy thử với code của bạn và kết quả đúng.

Tạo file `code/bai_tap_1.py`. Khi chạy, file này sẽ in lại toàn bộ kết quả cũ của `transformations.py` trước, vì lệnh `import` chạy cả các dòng `print` trong file đó. Phần mới nằm sau dòng `===== BAI TAP 1 =====`.

**Bước 1 trên 3: hình vuông và hàm đo khoảng cách**

```python
import math
from transformations import rotation_2d, scaling_2d, shearing_2d, mat_vec_mul

print("\n===== BAI TAP 1 =====")
square = [[0, 0], [1, 0], [1, 1], [0, 1]]


def khoang_cach(p, q):
    return math.sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)


def cac_khoang_cach(pts):
    # 4 canh + 2 duong cheo
    cap = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (1, 3)]
    return [khoang_cach(pts[i], pts[j]) for i, j in cap]
```

- `square` là 4 góc của hình vuông cạnh 1, đi vòng ngược chiều kim đồng hồ.
- `khoang_cach` tính khoảng cách giữa 2 điểm bằng định lý Pytago: √(Δx² + Δy²).
- `cap` là danh sách 6 cặp góc cần đo: 4 cạnh và 2 đường chéo. Ví dụ `(0, 2)` là góc 0 nối với góc 2.

**Bước 2 trên 3: áp 3 phép biến đổi lên hình vuông**

```python
phep = {
    "Xoay 45": rotation_2d(math.pi / 4),
    "Co gian (2, 0.5)": scaling_2d(2, 0.5),
    "Nghieng kx=1": shearing_2d(1, 0),
}

for ten, M in phep.items():
    moi = [mat_vec_mul(M, p) for p in square]
    print(ten, [[round(x, 4) for x in p] for p in moi])
```

- `phep` là một từ điển (dict): mỗi tên đi kèm một ma trận. `.items()` lấy từng cặp (tên, ma trận).
- Mỗi góc `p` của hình vuông được nhân với ma trận `M`.

**Bước 3 trên 3: kiểm tra phép xoay giữ nguyên khoảng cách**

```python
xoay = [mat_vec_mul(rotation_2d(math.pi / 4), p) for p in square]
truoc = cac_khoang_cach(square)
sau = cac_khoang_cach(xoay)
print("Truoc:", [round(d, 4) for d in truoc])
print("Sau  :", [round(d, 4) for d in sau])
print("Xoay giu khoang cach?", all(abs(a - b) < 1e-9 for a, b in zip(truoc, sau)))
```

- `zip(truoc, sau)` ghép từng cặp (khoảng cách trước, khoảng cách sau).
- `all(...)` trả về `True` chỉ khi **mọi** cặp đều gần bằng nhau. Phép so gần đúng `< 1e-9` giống Bài tập 1 của bài trước.

**Kết quả mong đợi:**
```
===== BAI TAP 1 =====
Xoay 45 [[0.0, 0.0], [0.7071, 0.7071], [0.0, 1.4142], [-0.7071, 0.7071]]
Co gian (2, 0.5) [[0, 0.0], [2, 0.0], [2, 0.5], [0, 0.5]]
Nghieng kx=1 [[0, 0], [1, 0], [2, 1], [1, 1]]
Truoc: [1.0, 1.0, 1.0, 1.0, 1.4142, 1.4142]
Sau  : [1.0, 1.0, 1.0, 1.0, 1.4142, 1.4142]
Xoay giu khoang cach? True
```

**Đọc kết quả:**
- **Xoay:** hình vuông đứng thành hình thoi, nhưng 4 cạnh vẫn dài 1 và 2 đường chéo vẫn dài √2 ≈ 1.4142.
- **Co giãn:** hình vuông thành hình chữ nhật 2 × 0.5. Diện tích vẫn là 1, khớp với det = 2 × 0.5 = 1.
- **Nghiêng:** hai góc trên bị đẩy sang phải 1 đơn vị, thành hình bình hành.

**Việc tiếp theo, dưới 2 phút:** gõ 3 bước, lưu, chạy `python3 bai_tap_1.py` trong thư mục `code/`, rồi so với kết quả mong đợi.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> ========== BAI TAP 1 ===========
> Xoay 45 [[0.0, 0.0], [0.7071, 0.7071], [0.0, 1.4142], [-0.7071, 0.7071]]
> Co gian (2, 0.5) [[0, 0.0], [2, 0.0], [2, 0.5], [0, 0.5]]
> Nghieng kx=1 [[0, 0], [1, 0], [2, 1], [1, 1]]
> Truoc:  [1.0, 1.0, 1.0, 1.0, 1.4142, 1.4142]
> Sau:  [1.0, 1.0, 1.0, 1.0, 1.4142, 1.4142]
> Xoay giu khoang cach? True

## Gia sư

*[công cụ: Bash]*

## Người học

> ===== BAI TAP 2 =====
> Tu viet: (5.0, 2.0)
> NumPy  : [5. 2.]
> Tong = 7.0 (trace = 7)
> Tich = 10.0 (det = 10)

## Gia sư

Bài tập 1 đúng hết. Các số khớp lời giải và kết quả kiểm tra là `True`. **Phần bài tập: xong 1 trên 3 bài.**

Bạn thường chọn xem lời giải, nên mình đưa luôn lời giải Bài tập 2. Mình đã chạy thử và kết quả đúng.

---

**Bài tập 2: trị riêng của `[[4, 2], [1, 3]]`**

**Phần A: tính tay.** Với `a = 4, b = 2, c = 1, d = 3`:
1. Vết: trace = a + d = 4 + 3 = **7**.
2. Định thức: det = a·d − b·c = 12 − 2 = **10**.
3. Phương trình đặc trưng: λ² − 7λ + 10 = 0.
4. Δ = 7² − 4·10 = 49 − 40 = 9, nên √Δ = 3.
5. λ = (7 ± 3) / 2, cho ra **λ₁ = 5** và **λ₂ = 2**.

Có một mẹo kiểm tra nhanh, đúng với mọi ma trận 2×2:
- **Tổng** các trị riêng bằng **trace**: 5 + 2 = 7.
- **Tích** các trị riêng bằng **det**: 5 × 2 = 10.

Kết hợp với phần trước: det là hệ số nhân diện tích, và nó cũng bằng tích các hệ số co giãn theo từng hướng riêng. Hai cách nhìn này khớp nhau.

**Phần B: kiểm tra bằng code.** Tạo file `code/bai_tap_2.py`:

```python
import numpy as np
from transformations import eigenvalues_2x2

print("\n===== BAI TAP 2 =====")
A = [[4, 2], [1, 3]]

tu_viet = eigenvalues_2x2(A)
print("Tu viet:", tu_viet)
print("NumPy  :", np.linalg.eigvals(np.array(A, dtype=float)))
print("Tong =", sum(tu_viet), "(trace = 7)")
print("Tich =", tu_viet[0] * tu_viet[1], "(det = 10)")
```

- `np.linalg.eigvals` chỉ trả về trị riêng, không trả vector riêng. Nó nhanh hơn `eig` khi bạn chỉ cần trị riêng.
- `dtype=float` yêu cầu NumPy dùng số thực.

**Kết quả mong đợi:**
```
===== BAI TAP 2 =====
Tu viet: (5.0, 2.0)
NumPy  : [5. 2.]
Tong = 7.0 (trace = 7)
Tich = 10.0 (det = 10)
```

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 bai_tap_2.py` trong thư mục `code/`, rồi nhắn "xong".

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> ====== BAI TAP 2 ========
> Tu viet:  (5.0, 2.0)
> NumPy:  [5. 2.]
> Tong = 7.0 (trace = 7)
> Tich = 10.0 (det = 10)
> ===== BAI TAP 3 =====
> ( 1.000,  0.000) -> ( 1.419,  0.400)
> ( 0.707,  0.707) -> ( 0.620,  0.773)
> ( 0.000,  1.000) -> (-0.542,  0.693)
> (-0.707,  0.707) -> (-1.387,  0.207)
> (-1.000,  0.000) -> (-1.419, -0.400)
> (-0.707, -0.707) -> (-0.620, -0.773)
> (-0.000, -1.000) -> ( 0.542, -0.693)
> ( 0.707, -0.707) -> ( 1.387, -0.207)
> det(M) = 1.2
> det(R)*det(S)*det(H) = 1.2

## Gia sư

Bài tập 2 đúng: tính tay, hàm tự viết và NumPy đều ra `5` và `2`. **Phần bài tập: xong 2 trên 3 bài.**

---

**Bài tập 3: ghép 3 phép biến đổi và áp lên 8 điểm trên đường tròn.** Mình đã chạy thử và kết quả đúng.

**Thứ tự làm:** xoay 30°, rồi co giãn (1.5, 0.8), rồi nghiêng kx = 0.3. Nhớ quy tắc đọc **từ phải sang trái**: phép làm trước nằm sát điểm nhất, nên ma trận ghép là `M = H @ S @ R`.

Tạo file `code/bai_tap_3.py`:

```python
import math
from transformations import rotation_2d, scaling_2d, shearing_2d, mat_vec_mul, mat_mul, det_2x2

print("\n===== BAI TAP 3 =====")
R = rotation_2d(math.radians(30))
S = scaling_2d(1.5, 0.8)
H = shearing_2d(0.3, 0)

# xoay truoc, roi co gian, roi nghieng: doc tu phai sang trai
M = mat_mul(H, mat_mul(S, R))

for k in range(8):
    goc = 2 * math.pi * k / 8
    p = [math.cos(goc), math.sin(goc)]
    q = mat_vec_mul(M, p)
    print(f"({p[0]:6.3f}, {p[1]:6.3f}) -> ({q[0]:6.3f}, {q[1]:6.3f})")

print("det(M) =", round(det_2x2(M), 6))
print("det(R)*det(S)*det(H) =", round(det_2x2(R) * det_2x2(S) * det_2x2(H), 6))
```

**Giải thích:**
- `math.radians(30)` đổi 30° sang radian, gọn hơn viết `math.pi / 6`.
- `mat_mul(H, mat_mul(S, R))`: tính `S @ R` trước, rồi lấy `H` nhân với kết quả đó.
- 8 điểm cách đều trên vòng tròn: góc thứ `k` là `2π·k/8`, tức là mỗi điểm cách nhau 45°. Điểm đó có tọa độ `(cos, sin)`, như đã giảng ở Phần 2.
- `:6.3f` in số rộng 6 ký tự, có 3 chữ số thập phân, để các cột thẳng hàng.

**Kết quả mong đợi:**
```
===== BAI TAP 3 =====
( 1.000,  0.000) -> ( 1.419,  0.400)
( 0.707,  0.707) -> ( 0.620,  0.773)
( 0.000,  1.000) -> (-0.542,  0.693)
(-0.707,  0.707) -> (-1.387,  0.207)
(-1.000,  0.000) -> (-1.419, -0.400)
(-0.707, -0.707) -> (-0.620, -0.773)
(-0.000, -1.000) -> ( 0.542, -0.693)
( 0.707, -0.707) -> ( 1.387, -0.207)
det(M) = 1.2
det(R)*det(S)*det(H) = 1.2
```

**Đọc kết quả:**
- Đường tròn biến thành một **hình elip nghiêng**. Mọi ma trận đều biến đường tròn thành elip (hoặc thành đoạn thẳng, nếu det = 0).
- Các điểm đối xứng qua tâm vẫn đối xứng. Ví dụ `(1, 0)` đi tới `(1.419, 0.4)`, và `(-1, 0)` đi tới `(-1.419, -0.4)`.
- **det(M) = 1.2 = 1 × 1.2 × 1.** Định thức của ma trận ghép bằng tích các định thức thành phần: `det(A @ B) = det(A) × det(B)`. Nói cách khác, hệ số nhân diện tích được nhân dồn qua từng bước.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 bai_tap_3.py` trong thư mục `code/`. Xong bài này là mình ghi chép và đóng Bài 3.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> ( 0.707, -0.707) -> ( 1.387, -0.207)
> det(M) = 1.2
> det(R)*det(S)*det(H) = 1.2
> # Bài giảng: 01-math-foundations/03-matrix-transformations
> 
> Bài gốc: upstream/phases/01-math-foundations/03-matrix-transformations/
> # Ghi chú: 01-math-foundations/03-matrix-transformations
> 
> Bài gốc: upstream/phases/01-math-foundations/03-matrix-transformations/
> # Ôn tập: 01-math-foundations/03-matrix-transformations
> 
> Bài gốc: upstream/phases/01-math-foundations/03-matrix-transformations/

## Gia sư

Bài tập 3 đúng. Giờ mình ghi chép và đóng bài.

## Gia sư

*[công cụ: Bash]*
