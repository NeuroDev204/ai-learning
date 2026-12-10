## Gia sư

*[công cụ: Bash]*

## Người học

> [6.70820393 2.23606798] 15.0 15.0
> [9.508032   0.77286964]

## Gia sư

**Bài 11: Phân rã giá trị suy biến (SVD, Singular Value Decomposition).** Bài này dài khoảng **120 phút**, nên mình chia làm 6 phần. Thư mục `lessons/01-math-foundations/11-singular-value-decomposition/` đã được tạo.

**Mục tiêu (4 việc):**
1. Tự viết SVD bằng phương pháp lặp lũy thừa (power iteration), và hiểu ý nghĩa hình học của U, Σ và Vᵀ.
2. Nén ảnh bằng SVD cắt ngắn (truncated SVD): đo mức nén so với lỗi tái tạo.
3. Tính ma trận giả nghịch đảo (pseudoinverse) để giải hệ phương trình "nhiều phương trình hơn ẩn".
4. Nối SVD với PCA (Bài 10), hệ gợi ý phim, và xử lý văn bản (LSA).

---

**Phần 1 trên 6: SVD làm gì?**

**Vấn đề:** ở Bài 3 và Bài 10, phân rã riêng (eigendecomposition) chỉ dùng được cho ma trận **vuông**, và không phải ma trận vuông nào cũng dùng được. Nhưng dữ liệu thật thường **chữ nhật**: 1000 người dùng × 2000 phim, hoặc 5000 văn bản × 30000 từ.

**SVD dùng được cho mọi ma trận**, mọi cỡ, không cần điều kiện gì.

**Ví dụ đời thường:** nặn một quả bóng đất sét thành quả trứng. Mọi ma trận đều làm đúng 3 việc theo thứ tự:
1. **Xoay** quả bóng. Vì là quả cầu nên trông vẫn y nguyên, nhưng các trục bên trong đã đổi hướng. Đây là bước **Vᵀ**.
2. **Kéo giãn hoặc ép** theo từng trục, biến quả cầu thành quả trứng (hình elip). Đây là bước **Σ** (đọc là "sigma").
3. **Xoay** quả trứng sang hướng cuối cùng. Đây là bước **U**.

```
A  =  U  ·  Σ  ·  Vᵀ
     xoay  giãn  xoay
```
Đọc từ phải sang trái, giống phép ghép biến đổi ở Bài 3.

**Ba thành phần:**

| Thành phần | Cỡ (với A cỡ m×n) | Ý nghĩa |
|---|---|---|
| **Vᵀ** | n×n | xoay trong không gian **đầu vào**. Các cột của V gọi là vector suy biến phải (right singular vectors) |
| **Σ** | m×n | ma trận đường chéo chứa các **giá trị suy biến (singular values)** σ₁ ≥ σ₂ ≥ … ≥ 0, là độ dài các trục của quả trứng |
| **U** | m×m | xoay trong không gian **đầu ra**. Các cột của U gọi là vector suy biến trái (left singular vectors) |

**Quan hệ cốt lõi:**
```
A · vᵢ = σᵢ · uᵢ
```
Ma trận A đưa hướng `vᵢ` tới hướng `uᵢ`, và kéo dài nó gấp `σᵢ` lần.

So với vector riêng (Bài 3), `A·v = λ·v`: ở đó hướng **giữ nguyên**. Còn ở SVD, hướng **được phép đổi** từ `v` sang `u`. Nhờ vậy SVD dùng được cho mọi ma trận.

**Ví dụ** (mình đã tính bằng NumPy):
- `A = [[3, 0], [4, 5]]` có σ = **6.708 và 2.236**. Tích 6.708 × 2.236 = **15**, đúng bằng det(A) = 3·5 − 0·4. Diện tích nhân lên bằng tích các hệ số kéo giãn, khớp với Bài 3.
- Ma trận chữ nhật `[[1, 2, 3], [4, 5, 6]]` (cỡ 2×3) không có vector riêng, nhưng vẫn có σ = **9.508 và 0.773**.

**Từ vựng:**

| Thuật ngữ | Nghĩa |
|---|---|
| singular value | hệ số kéo giãn theo một trục, luôn ≥ 0 |
| orthogonal matrix | ma trận chỉ xoay hoặc lật, không làm méo hình (Uᵀ·U = I) |
| rank | hạng: số giá trị suy biến khác 0, tức số chiều "thật" của ma trận |

**Việc tiếp theo, dưới 2 phút:** nhắn "tiếp" để sang Phần 2: viết SVD dưới dạng tổng của các lớp, và vì sao chỉ giữ vài lớp đầu là đủ để nén dữ liệu.

Mình chưa làm: chưa đọc phần code của bài gốc; mình sẽ đọc và chạy thử trước khi đưa code cho bạn.

## Người học

tiep

## Gia sư

*[công cụ: Bash]*

## Người học

> ### Truncated SVD: low-rank approximation
> 
> The Eckart-Young-Mirsky theorem states that the best $\text{rank-}k$ approximation to $A$ (in both Frobenius and spectral norm) is obtained by keeping only the top $k$ singular values and their corresponding vectors:
> 
> ```math
> \begin{aligned}
> & A_k = U_k \cdot \Sigma_k \cdot V_k^T \\[6pt]
> & \text{where:} \\
> & \quad U_k \text{ is } m \times k \quad \text{(first } k \text{ columns of } U\text{)} \\
> & \quad \Sigma_k \text{ is } k \times k \quad \text{(top-l… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Cac gia tri suy bien: [8.6125 4.     2.4133 0.    ]
> U @ diag(s) @ Vt == A ? True
> Giu 1 lop: loi = 4.6716, du doan tu sigma = 4.6716
> Giu 2 lop: loi = 2.4133, du doan tu sigma = 2.4133
> Giu 3 lop: loi = 0.0000, du doan tu sigma = 0.0000
> Giu 4 lop: loi = 0.0000, du doan tu sigma = 0.0000
> Tri rieng cua ma tran hiep phuong sai: [5.2519 0.8179 0.0839]
> sigma^2 / (n - 1):                   [5.2519 0.8179 0.0839]

## Gia sư

**Phần 1 trên 6 xong.**

---

**Phần 2 trên 6: SVD là tổng của các "lớp", và giữ vài lớp đầu là đủ**

**Ví dụ đời thường:** họa sĩ vẽ chân dung theo từng lớp.
- **Lớp 1:** phác hình dáng tổng thể. Đã nhận ra là một khuôn mặt.
- **Lớp 2:** thêm mắt, mũi, miệng.
- **Lớp 3 trở đi:** nếp nhăn, sợi tóc, những chi tiết ngày càng nhỏ.

Dừng ở lớp 10 thì bức tranh đã rất giống, và các lớp sau chỉ thêm chi tiết vụn.

**Dạng tổng các lớp (outer product form):**
```
A = σ₁·u₁·v₁ᵀ + σ₂·u₂·v₂ᵀ + … + σᵣ·uᵣ·vᵣᵀ
```
- Mỗi số hạng `σᵢ·uᵢ·vᵢᵀ` là **một lớp**: một ma trận **hạng 1** (rank-1), tạo bằng cách nhân một cột `uᵢ` với một hàng `vᵢᵀ`. Phép nhân này gọi là tích ngoài (outer product).
- σ lớn nghĩa là lớp đó quan trọng. Các σ đã được xếp giảm dần, nên lớp đầu luôn quan trọng nhất.

**SVD cắt ngắn (truncated SVD):** chỉ giữ **k lớp đầu**, gọi là A_k.
- **Định lý Eckart–Young:** A_k là **ma trận hạng k tốt nhất có thể** để xấp xỉ A. Không có ma trận hạng k nào khác gần A hơn.
- **Lỗi** bằng căn của tổng bình phương các σ **bị bỏ đi**: √(σₖ₊₁² + … + σᵣ²). Nghĩa là chỉ cần nhìn các σ là biết trước bỏ đi bao nhiêu thông tin.

**SVD chính là PCA:** với dữ liệu X **đã căn giữa**, thì:
- các vector suy biến phải **V** chính là các **hướng chính** ở Bài 10;
- σᵢ² / (n − 1) chính là **trị riêng** của ma trận hiệp phương sai.

Thực tế scikit-learn tính PCA bằng SVD, vì cách này nhanh và chính xác hơn.

---

Tạo file `lessons/01-math-foundations/11-singular-value-decomposition/code/svd_numpy.py`:

```python
import numpy as np

A = np.array([[3.0, 1.0, 2.0, 0.0],
              [1.0, 3.0, 0.0, 2.0],
              [2.0, 0.0, 3.0, 1.0],
              [4.0, 4.0, 2.0, 2.0],
              [0.0, 2.0, 1.0, 3.0]])

U, s, Vt = np.linalg.svd(A, full_matrices=False)
print("Cac gia tri suy bien:", np.round(s, 4))
print("U @ diag(s) @ Vt == A ?", np.allclose(U @ np.diag(s) @ Vt, A))

A_k = np.zeros_like(A)
for k in range(len(s)):
    A_k += s[k] * np.outer(U[:, k], Vt[k])
    err = np.linalg.norm(A - A_k)
    du_doan = np.sqrt(np.sum(s[k + 1:] ** 2))
    print(f"Giu {k + 1} lop: loi = {err:.4f}, du doan tu sigma = {du_doan:.4f}")

# Ket noi voi PCA (Bai 10)
np.random.seed(0)
X = np.random.normal(0, 1, (200, 3)) @ np.array([[2.0, 0, 0], [1, 1, 0], [0, 0, 0.3]])
Xc = X - X.mean(axis=0)
_, s2, _ = np.linalg.svd(Xc, full_matrices=False)
eigvals = np.sort(np.linalg.eigvalsh(np.cov(Xc, rowvar=False)))[::-1]
print("Tri rieng cua ma tran hiep phuong sai:", np.round(eigvals, 4))
print("sigma^2 / (n - 1):                  ", np.round(s2 ** 2 / (len(X) - 1), 4))
```

**Giải thích:**
- `A` có 5 hàng, 4 cột. **Hàng 4 = hàng 1 + hàng 2**, nên một hàng là thừa. Hạng của A chỉ là 3, không phải 4.
- `np.linalg.svd(A, full_matrices=False)` trả về 3 thứ:
  - `U`, cỡ 5×4;
  - `s`: chỉ là **danh sách** các σ, không phải ma trận;
  - `Vt`: chính là Vᵀ, đã chuyển vị sẵn.
  - `full_matrices=False` bỏ các cột thừa của U mà không σ nào dùng tới. Kiểu SVD gọn này gọi là "SVD rút gọn" (thin SVD).
- `np.diag(s)` đặt các σ lên đường chéo của một ma trận vuông.
- `np.allclose` so hai ma trận, cho phép sai số float rất nhỏ. Đây là `la_don_vi` của Bài 2, nhưng có sẵn.
- `np.outer(u, v)` là tích ngoài: cột × hàng, ra ma trận 5×4 hạng 1. Vòng lặp **cộng dần từng lớp** vào `A_k`.
- `np.linalg.norm(A - A_k)` là **chuẩn Frobenius**: căn của tổng bình phương mọi ô chênh lệch. Đây là "khoảng cách" giữa hai ma trận.
- `s[k + 1:]` là các σ **chưa được cộng vào**.
- Phần PCA:
  - `np.linalg.eigvalsh` chỉ lấy trị riêng, là bản dành cho ma trận đối xứng của `eigvals` (Bài 3).
  - `np.sort(...)[::-1]` xếp giảm dần.

**Kết quả mong đợi** (mình đã chạy thử):
```
Cac gia tri suy bien: [8.6125 4.     2.4133 0.    ]
U @ diag(s) @ Vt == A ? True
Giu 1 lop: loi = 4.6716, du doan tu sigma = 4.6716
Giu 2 lop: loi = 2.4133, du doan tu sigma = 2.4133
Giu 3 lop: loi = 0.0000, du doan tu sigma = 0.0000
Giu 4 lop: loi = 0.0000, du doan tu sigma = 0.0000
Tri rieng cua ma tran hiep phuong sai: [5.2519 0.8179 0.0839]
sigma^2 / (n - 1):                   [5.2519 0.8179 0.0839]
```

**Đọc kết quả:**
- **σ₄ = 0:** SVD tự phát hiện có một hàng thừa, nên hạng = 3. Giữ 3 lớp là tái tạo **hoàn hảo** A, lỗi bằng 0.
- Lỗi đo thật luôn **bằng đúng** con số dự đoán từ các σ bị bỏ. Đây là định lý Eckart–Young được kiểm chứng bằng số.
- Hai dòng cuối giống hệt nhau, nghĩa là **SVD trên dữ liệu đã căn giữa cũng chính là PCA**.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 svd_numpy.py` trong thư mục `code/`, rồi nhắn "xong".

Mình chưa làm: đã bỏ phần Netflix, LSA và pseudoinverse khỏi phần này; chúng sẽ có ở các phần sau.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 1
> svd_numpy.py
> Cac gia tri suy bien: [8.6125 4.     2.4133 0.    ]
> U @ diag(s) @ Vt == A ? True
> Giu 1 lop: loi = 4.6716, du doan tu sigma = 4.0000
> Giu 2 lop: loi = 2.4133, du doan tu sigma = 2.4133
> Giu 3 lop: loi = 0.0000, du doan tu sigma = 0.0000
> Traceback (most recent call last):
>   File "~/Documents/AI/ai-learning/lessons/01-math-foundations/11-singular-value-decomposition/code/svd_numpy.py", line 16, in <module>
>     du_doan = np.sqrt(np.sum(s[k + 1] ** 2))
>                          … [đã cắt]

## Gia sư

Chương trình dừng với lỗi `IndexError: index 4 is out of bounds`.

**Vị trí lỗi:** dòng 16 trong `svd_numpy.py`:
```python
    du_doan = np.sqrt(np.sum(s[k + 1] ** 2))
```

**Nguyên nhân:** thiếu dấu `:`, giống lỗi `row[j+1]` ở Bài 2.
- `s[k + 1]` lấy **một** giá trị σ. Ở vòng đầu, nó chỉ lấy σ₂ = 4, nên dòng "Giu 1 lop" dự đoán ra `4.0000` thay vì `4.6716`.
- Ở vòng cuối, k + 1 = 4 vượt ra ngoài danh sách 4 phần tử (chỉ số 0 đến 3), nên Python báo lỗi.
- `s[k + 1:]` mới đúng: lấy **tất cả** các σ từ vị trí k + 1 đến hết. Khi k + 1 vượt quá cuối danh sách, nó trả về danh sách rỗng, có tổng bằng 0, nên không báo lỗi.

**Cách sửa:**
```python
    du_doan = np.sqrt(np.sum(s[k + 1:] ** 2))
```

**Việc tiếp theo, dưới 2 phút:** sửa, lưu, chạy lại. Kết quả đúng là `Giu 1 lop: loi = 4.6716, du doan tu sigma = 4.6716`, và cuối cùng có 2 dòng trị riêng giống nhau.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Cac gia tri suy bien: [8.6125 4.     2.4133 0.    ]
> U @ diag(s) @ Vt == A ? True
> Giu 1 lop: loi = 4.6716, du doan tu sigma = 4.6716
> Giu 2 lop: loi = 2.4133, du doan tu sigma = 2.4133
> Giu 3 lop: loi = 0.0000, du doan tu sigma = 0.0000
> Giu 4 lop: loi = 0.0000, du doan tu sigma = 0.0000
> Tri rieng cua ma tran hiep phuong sai: [5.2519 0.8179 0.0839]
> sigma^2 / (n-1):  [5.2519 0.8179 0.0839]
> ## Build It
> 
> ### Step 1: SVD from scratch using power iteration
> 
> The idea: to find the largest singular value an… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 1
> Traceback (most recent call last):
>   File "~/.claude-tmp/claude-1000/s/732689411374/scratchpad/svd_scratch.py", line 49, in <module>
>     U_ours, S_ours, V_ours = svd_from_scratch(A)
>     ^^^^^^^^^^^^^^^^^^^^^^
> TypeError: cannot unpack non-iterable NoneType object

## Gia sư

*[công cụ: Bash]*

## Người học

> Tri rieng lon nhat: 3.0 | vector: [0.7071 0.7071]
> Our singular values:   [3.4038 2.2974 1.0119 0.4588]
> NumPy singular values: [3.4038 2.2974 1.0119 0.4588]
> Reconstruction error: 0.00000000

## Gia sư

Code chạy đúng: lỗi khớp từng dòng với dự đoán từ các σ, và hai dòng trị riêng giống hệt nhau. **Phần 2 trên 6 xong.**

---

**Phần 3 trên 6: Tự viết SVD bằng lặp lũy thừa (power iteration)**

**Ví dụ đời thường:** thả một chiếc lá xuống dòng sông có nhiều nhánh. Ban đầu chiếc lá trôi lung tung. Sau một lúc, nó luôn bị cuốn theo **dòng chảy mạnh nhất**. Lặp lũy thừa hoạt động giống vậy:
1. Bắt đầu với một vector ngẫu nhiên `v`.
2. Lặp lại nhiều lần: nhân với ma trận M, rồi chuẩn hóa về độ dài 1 (Bài 2).
3. Mỗi lần nhân, thành phần dọc theo **hướng riêng có trị riêng lớn nhất** được kéo dài nhiều hơn các hướng khác (Bài 3). Sau khoảng 100 lần, `v` chỉ còn hướng đó.

**Từ đó suy ra SVD**, dựa vào ý ở Phần 2: σ² là trị riêng của **AᵀA**, và V là các vector riêng của nó.
1. Lặp lũy thừa trên `AᵀA` để tìm `v₁` và λ₁. Khi đó **σ₁ = √λ₁**.
2. `u₁ = A·v₁ / σ₁`, suy ra từ `A·v = σ·u` ở Phần 1.
3. **"Bóc" lớp đó ra (deflation):** `A ← A − σ₁·u₁·v₁ᵀ`. Phần còn lại không còn lớp 1, nên lần lặp tiếp theo sẽ tìm ra lớp 2.
4. Lặp lại cho tới khi đủ k lớp, hoặc khi phần còn lại gần như bằng 0.

Tạo file `code/svd_scratch.py`:

```python
import numpy as np


def power_iteration(M, num_iters=100):
    n = M.shape[1]
    v = np.random.randn(n)
    v = v / np.linalg.norm(v)

    for _ in range(num_iters):
        Mv = M @ v
        v = Mv / np.linalg.norm(Mv)

    eigenvalue = v @ M @ v
    return eigenvalue, v


def svd_from_scratch(A, k=None):
    m, n = A.shape
    if k is None:
        k = min(m, n)

    sigmas = []
    us = []
    vs = []

    A_residual = A.copy().astype(float)

    for _ in range(k):
        AtA = A_residual.T @ A_residual
        eigenvalue, v = power_iteration(AtA, num_iters=200)

        if eigenvalue < 1e-10:
            break

        sigma = np.sqrt(eigenvalue)
        u = A_residual @ v / sigma

        sigmas.append(sigma)
        us.append(u)
        vs.append(v)

        A_residual = A_residual - sigma * np.outer(u, v)

    U = np.column_stack(us) if us else np.empty((m, 0))
    S = np.array(sigmas)
    V = np.column_stack(vs) if vs else np.empty((n, 0))

    return U, S, V


if __name__ == "__main__":
    np.random.seed(0)
    M = np.array([[2.0, 1.0], [1.0, 2.0]])
    lam, v = power_iteration(M, num_iters=50)
    print("Tri rieng lon nhat:", round(lam, 4), "| vector:", np.round(v, 4))

    np.random.seed(42)
    A = np.random.randn(5, 4)

    U_ours, S_ours, V_ours = svd_from_scratch(A)
    U_np, S_np, Vt_np = np.linalg.svd(A, full_matrices=False)

    print("Our singular values:  ", np.round(S_ours, 4))
    print("NumPy singular values:", np.round(S_np, 4))

    A_reconstructed = U_ours @ np.diag(S_ours) @ V_ours.T
    print(f"Reconstruction error: {np.linalg.norm(A - A_reconstructed):.8f}")
```

**Giải thích `power_iteration`:**
- `np.random.randn(n)` tạo vector ngẫu nhiên, sau đó chia cho độ dài để có độ dài 1.
- Vòng lặp nhân với M rồi chuẩn hóa lại. Phải chuẩn hóa, vì nếu không thì các số sẽ phình to vô hạn, như ví dụ 1.1²⁰ ở Bài 3.
- `v @ M @ v` cho ra trị riêng: vì `M·v ≈ λ·v` và `v·v = 1`, nên `v·(M·v) = λ`.

**Giải thích `svd_from_scratch`:**
- `k = min(m, n)`: ma trận m×n có tối đa min(m, n) giá trị σ.
- `A.copy().astype(float)` tạo **bản sao** dạng số thực, để khi bóc lớp không làm hỏng A gốc.
- `if eigenvalue < 1e-10: break`: phần còn lại gần như bằng 0, nên dừng sớm. Đây là trường hợp ma trận có hạng nhỏ hơn k, như σ₄ = 0 ở Phần 2.
- `A_residual - sigma * np.outer(u, v)` là bước bóc lớp, chính là dạng tổng các lớp ở Phần 2, nhưng **trừ** ngược lại.
- `np.column_stack(us)` ghép các vector thành các **cột** của ma trận.
- `... if us else np.empty((m, 0))`: phòng khi không tìm được σ nào, ví dụ khi A toàn số 0.
- Lưu ý: hàm này trả về **V**, không phải Vᵀ. Vì vậy khi tái tạo phải viết `V_ours.T`.

**Kết quả mong đợi** (mình đã chạy thử):
```
Tri rieng lon nhat: 3.0 | vector: [0.7071 0.7071]
Our singular values:   [3.4038 2.2974 1.0119 0.4588]
NumPy singular values: [3.4038 2.2974 1.0119 0.4588]
Reconstruction error: 0.00000000
```
- Dòng 1: `[[2, 1], [1, 2]]` là ma trận ở Bài 3. Trị riêng lớn nhất là 3, vector riêng là `[1, 1]`. Sau khi chuẩn hóa, `[1, 1]` thành `[0.7071, 0.7071]`. Lặp lũy thừa đã tìm ra đúng.
- Các σ tự viết **khớp NumPy**, và tái tạo lại A không lệch chút nào.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 svd_scratch.py`, rồi nhắn "xong".

Mình chưa nói tới một điểm: tính qua AᵀA sẽ bình phương sai số số học. Bài gốc giải thích rằng NumPy dùng thuật toán khác để tránh điều này. Mình sẽ nhắc lại ở phần tổng kết.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> svd_numpy.py
> svd_scratch.py
> Tri rieng lon nhat:  3.0 | vector: [0.7071 0.7071]
> Our singular values:  [3.4038 2.2974 1.0119 0.4588]
> NumPy singular values:  [3.4038 2.2974 1.0119 0.4588]
> Reconstruction error: 0.00000000

## Gia sư

*[công cụ: Bash]*

## Người học

> 5ea2f48 wip: 01-math-foundations/11 svd_numpy, svd_scratch
> ### Step 3: Image compression demo
> 
> ```python
> def compress_image_svd(image_matrix, k):
>     U, S, Vt = np.linalg.svd(image_matrix, full_matrices=False)
>     compressed = U[:, :k] @ np.diag(S[:k]) @ Vt[:k, :]
>     return compressed
> 
> image = np.random.seed(42)
> rows, cols = 200, 300
> image = np.random.randn(rows, cols)
> 
> for k in [1, 5, 10, 20, 50]:
>     compressed = compress_image_svd(image, k)
>     error = np.linalg.norm(image - compressed) / np… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Anh co cau truc
>   k=  1  error=0.2518  storage=0.8%
>   k=  5  error=0.0868  storage=4.2%
>   k= 10  error=0.0504  storage=8.3%
>   k= 20  error=0.0275  storage=16.7%
>   k= 50  error=0.0000  storage=41.8%
> Nhieu ngau nhien
>   k=  1  error=0.9920  storage=0.8%
>   k=  5  error=0.9613  storage=4.2%
>   k= 10  error=0.9248  storage=8.3%
>   k= 20  error=0.8564  storage=16.7%
>   k= 50  error=0.6717  storage=41.8%

## Gia sư

Code chạy đúng: các σ tự viết khớp NumPy, và lỗi tái tạo bằng 0. Mình đã lưu tiến độ vào git, commit `5ea2f48`. **Phần 3 trên 6 xong.**

---

**Phần 4 trên 6: Nén ảnh bằng SVD**

**Ví dụ đời thường:** một ảnh xám là một **ma trận số**, mỗi ô là độ sáng của một điểm ảnh. Ảnh 200×300 cần lưu 60.000 số.

Với SVD cắt ngắn, chỉ cần lưu k lớp. Mỗi lớp gồm:
- một cột `u`: 200 số;
- một hàng `v`: 300 số;
- một giá trị `σ`: 1 số.

```
Dung lượng = k × (200 + 300 + 1)    so với    200 × 300
```
Ví dụ k = 10 cần 5.010 số, tức **8.3%** dung lượng gốc.

**Bài gốc dùng một ma trận ngẫu nhiên làm "ảnh".** Mình thêm một **ảnh có cấu trúc** (nền sáng dần, một hình tròn, một hình chữ nhật) để so sánh. Lý do: ảnh thật có cấu trúc, nên các σ **giảm rất nhanh**. Nhiễu thì không có cấu trúc gì, nên các σ gần như ngang nhau.

Tạo file `code/nen_anh.py`:

```python
import numpy as np


def compress_image_svd(image_matrix, k):
    U, S, Vt = np.linalg.svd(image_matrix, full_matrices=False)
    return U[:, :k] @ np.diag(S[:k]) @ Vt[:k, :]


rows, cols = 200, 300
y, x = np.mgrid[0:rows, 0:cols]
anh_that = (x / cols                                             # nen sang dan tu trai qua phai
            + 1.0 * ((x - 150) ** 2 + (y - 100) ** 2 < 60 ** 2)  # hinh tron
            + 0.5 * ((x > 20) & (x < 80) & (y > 30) & (y < 170)))  # hinh chu nhat

np.random.seed(42)
nhieu = np.random.randn(rows, cols)

for ten, image in [("Anh co cau truc", anh_that), ("Nhieu ngau nhien", nhieu)]:
    print(ten)
    for k in [1, 5, 10, 20, 50]:
        compressed = compress_image_svd(image, k)
        error = np.linalg.norm(image - compressed) / np.linalg.norm(image)
        ratio = k * (rows + cols + 1) / (rows * cols)
        print(f"  k={k:>3d}  error={error:.4f}  storage={ratio:.1%}")
```

**Giải thích:**
- `U[:, :k] @ np.diag(S[:k]) @ Vt[:k, :]` là **SVD cắt ngắn**:
  - k **cột** đầu của U, cỡ 200×k;
  - k giá trị σ đầu, đặt thành ma trận đường chéo k×k;
  - k **hàng** đầu của Vt, cỡ k×300.
  - Nhân lại được 200×300. Đây chính là cách viết gọn của "cộng k lớp" ở Phần 2.
- `np.mgrid[0:rows, 0:cols]` tạo hai ma trận tọa độ:
  - `y[i][j] = i` là số thứ tự hàng;
  - `x[i][j] = j` là số thứ tự cột.
  - Nhờ vậy có thể vẽ hình bằng công thức áp lên cả ảnh cùng lúc.
- Vẽ ảnh:
  - `x / cols`: độ sáng tăng dần từ 0 (bên trái) tới 1 (bên phải).
  - `(x - 150)**2 + (y - 100)**2 < 60**2`: điểm nằm trong hình tròn tâm (150, 100), bán kính 60. Phép so sánh cho `True`/`False`. Khi nhân với số, `True` = 1 và `False` = 0.
  - `&` là "và" áp lên từng ô. Bốn điều kiện cùng đúng thì điểm nằm trong hình chữ nhật.
- `error` là **lỗi tương đối**: độ lớn phần lệch chia cho độ lớn ảnh gốc. Ví dụ 0.05 nghĩa là lệch 5%.
- `{ratio:.1%}` in dưới dạng phần trăm.

**Kết quả mong đợi** (mình đã chạy thử):
```
Anh co cau truc
  k=  1  error=0.2518  storage=0.8%
  k=  5  error=0.0868  storage=4.2%
  k= 10  error=0.0504  storage=8.3%
  k= 20  error=0.0275  storage=16.7%
  k= 50  error=0.0000  storage=41.8%
Nhieu ngau nhien
  k=  1  error=0.9920  storage=0.8%
  k=  5  error=0.9613  storage=4.2%
  k= 10  error=0.9248  storage=8.3%
  k= 20  error=0.8564  storage=16.7%
  k= 50  error=0.6717  storage=41.8%
```

**Đọc kết quả:**
- **Ảnh có cấu trúc:** chỉ dùng **8.3%** dung lượng mà lỗi đã còn **5%**. Tới k = 50 thì lỗi gần như bằng 0, vì ảnh chỉ có vài hình đơn giản nên số chiều thật (hạng) của nó nhỏ.
- **Nhiễu:** dùng tới 42% dung lượng mà vẫn lệch 67%. Nhiễu không có "hình dáng chung" nào để SVD tóm tắt.
- **Bài học:** SVD nén tốt **chỉ khi** dữ liệu có cấu trúc. Ảnh thật, bảng đánh giá phim, văn bản đều có cấu trúc như vậy.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 nen_anh.py`, rồi nhắn "xong".

Mình chưa làm: không vẽ ảnh ra màn hình, vì matplotlib chưa được cài, nên chỉ có các con số. Bài gốc cũng không vẽ ảnh.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> nen_anh.py
> svd_numpy.py
> svd_scratch.py
> Anh co cau truc
> k=  1 error=0.1993 storage=0.8%
> k=  5 error=0.0912 storage=4.2%
> k= 10 error=0.0529 storage=8.3%
> k= 20 error=0.0289 storage=16.7%
> k= 50 error=0.0000 storage=41.8%
> Nhieu ngau nhien
> k=  1 error=0.9920 storage=0.8%
> k=  5 error=0.9613 storage=4.2%
> k= 10 error=0.9248 storage=8.3%
> k= 20 error=0.8564 storage=16.7%
> k= 50 error=0.6717 storage=41.8%

## Gia sư

*[công cụ: Bash]*

## Người học

> 11:anh_that = (x / cols
> 12:            + 1.0 * ((x - 150) ** 2 + (y - 100) ** 2 < 60 ** 2)
> 13:            + 0.5 * ((x > 20) & (x < 80) & (y > 30) & (y < 170)))
> 18:for ten, image in [("Anh co cau truc", anh_that), ("Nhieu ngau nhien", nhieu)]:

## Gia sư

*[công cụ: Bash]*

## Người học

> 6c6
> < x, y = np.mgrid[0:rows, 0:cols]
> ---
> > y, x = np.mgrid[0:rows, 0:cols]
> 18c18
> <         print(f"k={k:>3d} error={error:.4f} storage={ratio:.1%}")
> ---
> >         print(f"  k={k:>3d}  error={error:.4f}  storage={ratio:.1%}")

## Gia sư

Phần nhiễu khớp hoàn toàn. Phần ảnh có cấu trúc lệch một chút: k = 1 ra `0.1993` thay vì `0.2518`.

**Vị trí lỗi:** dòng 6 trong `nen_anh.py`:
```python
x, y = np.mgrid[0:rows, 0:cols]
```

**Nguyên nhân:** `np.mgrid` trả về **tọa độ hàng trước, tọa độ cột sau**. Bạn đặt tên ngược lại, nên:
- `x` thành số thứ tự **hàng** (dọc), còn `y` thành số thứ tự **cột** (ngang);
- nền sáng dần theo chiều **trên xuống dưới** thay vì trái sang phải;
- hình tròn và hình chữ nhật bị lật theo đường chéo.

Ảnh vẫn có cấu trúc, nên SVD vẫn nén tốt, chỉ là các con số khác đi. Đây không phải lỗi làm hỏng chương trình, mà là vẽ sai ảnh.

**Cách sửa:**
```python
y, x = np.mgrid[0:rows, 0:cols]
```
Cách nhớ: ma trận luôn đánh số **(hàng, cột)**, tức là (y, x), giống `.shape` = (rows, cols).

**Việc tiếp theo, dưới 2 phút:** sửa, lưu, chạy lại. Dòng đầu tiên đúng là `k=  1  error=0.2518`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Anh co cau truc
> k=  1 error=0.2518 storage=0.8%
> k=  5 error=0.0868 storage=4.2%
> 8 sigma dau: [44.9   5.49  5.34  5.23  5.12  4.97  4.92  4.82]
> k= 1: loi so voi anh sach = 3.6808
> k= 2: loi so voi anh sach = 6.6107
> k= 5: loi so voi anh sach = 11.2097
> k=20: loi so voi anh sach = 20.3962
> Anh nhieu:  loi so voi anh sach = 27.0248
> 
> Nghiem bang SVD:      [1.5    1.6667]
> np.linalg.pinv:       [1.5    1.6667]
> np.linalg.lstsq:      [1.5    1.6667]
> A @ x = [3.1667 4.6667 6.1667] so voi b = [3. 5. 6.]

## Gia sư

Kết quả đã đúng: `k=  1  error=0.2518`. **Phần 4 trên 6 xong.**

---

**Phần 5 trên 6: Khử nhiễu và giả nghịch đảo (pseudoinverse)**

**Ý 1: Khử nhiễu (noise reduction)**

**Ví dụ đời thường:** nghe radio có tiếng rè. Giọng phát thanh viên là **tín hiệu mạnh, có quy luật**. Tiếng rè là **nhiễu yếu, rải đều khắp nơi**. Ta chỉ giữ phần mạnh.

Khi nhìn các σ của dữ liệu có nhiễu:
- **Tín hiệu** dồn vào vài σ đầu, có giá trị **rất lớn**.
- **Nhiễu** rải đều ra mọi σ, có giá trị **nhỏ và gần bằng nhau**. Phần này gọi là "sàn nhiễu" (noise floor).

Giữa hai nhóm có một **khoảng cách (gap)** rõ rệt. Cắt ngay tại khoảng cách đó thì nhiễu sẽ bị loại.

**Ý 2: Giả nghịch đảo (pseudoinverse), viết là A⁺**

**Ví dụ đời thường:** bạn có 3 điểm đo `(1, 3)`, `(2, 5)`, `(3, 6)` và muốn tìm đường thẳng `y = a·x + c` đi qua cả ba. Ba điểm này không thẳng hàng, nên **không có đường nào đi qua đúng cả 3**. Ta tìm đường **gần nhất**: đường làm tổng bình phương sai số nhỏ nhất. Cách tìm này gọi là **bình phương tối thiểu (least squares)**.

Viết thành ma trận: 3 phương trình, 2 ẩn (a và c):
```
[1 1]   [a]   [3]
[2 1] · [c] = [5]
[3 1]         [6]
```
A có cỡ 3×2, không vuông, nên **không có nghịch đảo** (Bài 2). SVD vẫn giải được:
```
A⁺ = V · Σ⁺ · Uᵀ        (Σ⁺: thay mỗi σ bằng 1/σ)
x  = A⁺ · b
```
Lý do: A "xoay, giãn, xoay". Muốn đi ngược lại thì xoay ngược, **co lại** (chia cho σ), rồi xoay ngược. Nếu có σ = 0 thì để nguyên 0, vì không thể đảo ngược một hướng đã bị ép bẹp (giống ma trận suy biến ở Bài 2).

Tạo file `code/khu_nhieu.py`:

```python
import numpy as np

np.random.seed(42)
clean = np.outer(np.sin(np.linspace(0, 4 * np.pi, 100)),
                 np.cos(np.linspace(0, 2 * np.pi, 80)))
noise = 0.3 * np.random.randn(100, 80)
noisy = clean + noise

U, S, Vt = np.linalg.svd(noisy, full_matrices=False)
print("8 sigma dau:", np.round(S[:8], 2))

for k in [1, 2, 5, 20]:
    denoised = U[:, :k] @ np.diag(S[:k]) @ Vt[:k, :]
    print(f"k={k:>2d}: loi so voi anh sach = {np.linalg.norm(denoised - clean):.4f}")
print(f"Anh nhieu:  loi so voi anh sach = {np.linalg.norm(noisy - clean):.4f}")

# Pseudoinverse
A = np.array([[1, 1], [2, 1], [3, 1]], dtype=float)
b = np.array([3, 5, 6], dtype=float)

U, S, Vt = np.linalg.svd(A, full_matrices=False)
A_pinv = Vt.T @ np.diag(1.0 / S) @ U.T

x_svd = A_pinv @ b
print("\nNghiem bang SVD:     ", np.round(x_svd, 4))
print("np.linalg.pinv:      ", np.round(np.linalg.pinv(A) @ b, 4))
print("np.linalg.lstsq:     ", np.round(np.linalg.lstsq(A, b, rcond=None)[0], 4))
print("A @ x =", np.round(A @ x_svd, 4), "so voi b =", b)
```

**Giải thích:**
- `np.linspace(0, 4π, 100)` tạo 100 số cách đều nhau từ 0 tới 4π.
- `clean = np.outer(sin, cos)` là "ảnh sạch". Nó là tích ngoài của một cột và một hàng, nên có **hạng đúng bằng 1**: chỉ có 1 lớp (Phần 2).
- `noisy` là ảnh sạch cộng nhiễu ngẫu nhiên.
- `Vt.T @ np.diag(1.0 / S) @ U.T` là công thức A⁺ = V·Σ⁺·Uᵀ:
  - `Vt.T` chính là V;
  - `1.0 / S` lấy nghịch đảo từng σ.
- `np.linalg.pinv` và `np.linalg.lstsq` là hai hàm có sẵn của NumPy, dùng để đối chiếu.

**Kết quả mong đợi** (mình đã chạy thử):
```
8 sigma dau: [44.9   5.49  5.34  5.23  5.12  4.97  4.92  4.82]
k= 1: loi so voi anh sach = 3.6808
k= 2: loi so voi anh sach = 6.6107
k= 5: loi so voi anh sach = 11.2097
k=20: loi so voi anh sach = 20.3962
Anh nhieu:  loi so voi anh sach = 27.0248

Nghiem bang SVD:      [1.5    1.6667]
np.linalg.pinv:       [1.5    1.6667]
np.linalg.lstsq:      [1.5    1.6667]
A @ x = [3.1667 4.6667 6.1667] so voi b = [3. 5. 6.]
```

**Đọc kết quả:**
- **Khoảng cách rất rõ:** σ₁ = 44.9, còn từ σ₂ trở đi chỉ khoảng 5 và đều nhau. Đó là sàn nhiễu. Vì vậy **k = 1** là tốt nhất, giảm lỗi từ 27.0 xuống 3.7 (giảm **86%**).
- Giữ thêm lớp thì lỗi lại **tăng**, vì các lớp sau chỉ chứa nhiễu. Bài gốc chọn k = 5 và kết quả kém hơn. Đây là lý do nên **nhìn các σ trước** rồi mới chọn k.
- **Pseudoinverse:** cả ba cách đều cho a = 1.5 và c = 1.667. Đường thẳng tốt nhất là `y = 1.5x + 1.667`.
  - Đường này đi **gần** cả 3 điểm (3.17 so với 3; 4.67 so với 5; 6.17 so với 6) nhưng không qua đúng điểm nào. Đó chính là "gần nhất có thể".

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 khu_nhieu.py`, rồi nhắn "xong".

Một lưu ý về code: `1.0 / S` sẽ lỗi khi có σ = 0. Ma trận A ở đây không có σ nào bằng 0. Hàm `np.linalg.pinv` tự xử lý trường hợp σ = 0.

## Người học

ghi lai tien trinh sau do push len git

## Gia sư

*[công cụ: Bash]*

## Người học

> nen_anh.py
> svd_numpy.py
> svd_scratch.py
> # Ghi chú: 01-math-foundations/11-singular-value-decomposition
> 
> Bài gốc: upstream/phases/01-math-foundations/11-singular-value-decomposition/
> AM lessons/01-math-foundations/11-singular-value-decomposition/code/nen_anh.py

## Gia sư

*[công cụ: Bash]*

## Người học

> 0
> 43510d1 wip: 01-math-foundations/11 parts 1-4 + resume notes
> ## main...origin/main

## Gia sư

Tiến trình đã được ghi lại và đẩy lên GitHub, commit `43510d1`. Nhánh `main` trên máy và `origin/main` đã khớp nhau.

1. **Code:** `svd_numpy.py`, `svd_scratch.py` và `nen_anh.py` (bản đã sửa lỗi `y, x`) đã có trên git.
2. **`ghi-chu.md`** ghi rõ:
   - đã xong Phần 1–4 trên 6;
   - việc tiếp theo là gõ `khu_nhieu.py`, kèm kết quả mong đợi;
   - phần còn lại sau đó (Phần 6, bài tập, đóng bài);
   - mốc giờ bắt đầu bài, dùng khi xuất nhật ký chat.
3. **Kiểm tra riêng tư:** không có email hay tên máy trong phần commit.

**Việc tiếp theo, dưới 2 phút:** tạo `code/khu_nhieu.py` và gõ đoạn code ở tin nhắn trước, rồi nhắn "xong". Nếu học tiếp trên máy khác, hãy nhắn "kéo code mới về rồi dạy tiếp".

Mình chưa làm: chưa xuất nhật ký chat của Bài 11. Việc đó sẽ làm khi đóng bài.

## Người học

<local-command-caveat>The command below was run directly in Claude Code, not sent to you as a request, and its output goes straight to the user. It's recorded here as context for later messages.</local-command-caveat>

## Người học

<command-name>/advisor</command-name>
            <command-message>advisor</command-message>
            <command-args></command-args>

## Người học

<local-command-stdout>Advisor set to Opus 5.5</local-command-stdout>

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 1
> * main...origin/main
> AM lessons/01-math-foundations/11-singular-value-decomposition/code/khu_nhieu.py
> khu_nhieu.py
> nen_anh.py
> svd_numpy.py
> svd_scratch.py
> 8 sigma dau: [44.9   5.49  5.34  5.23  5.12  4.97  4.92  4.82]
> k= 1: loi so voi anh sach = 3.6808
> k= 2: loi so voi anh sach = 6.6107
> k= 5: loi so voi anh sach = 11.2097
> k=20: loi so voi anh sach = 20.3962
> Anh nhieu: loi so voi anh sach =27.0248
> 
> Nghiem bang SVD:  [1.5    1.6667]
> np.linalg.pinv:  [1.5    1.6667]
> Traceback (most recen… [đã cắt]

## Gia sư

Phần khử nhiễu chạy đúng, và cả hai dòng pseudoinverse đầu tiên cũng đúng. Chương trình dừng ở dòng 28 với lỗi `AttributeError`.

**Vị trí lỗi:** dòng 28 trong `khu_nhieu.py`:
```python
print("np.linalg.lstsq: ", np.round.lstsq(A, b, rcont=None)[0], 4)
```

**Nguyên nhân:** có 3 lỗi gõ trong cùng một dòng:
1. `np.round.lstsq`: thiếu `(np.linalg`. `lstsq` nằm trong `np.linalg`, không nằm trong `np.round`.
2. `rcont`: đúng phải là `rcond`.
3. Dấu ngoặc đặt sai: số `4` phải nằm **bên trong** `np.round(...)` để làm tròn 4 chữ số. Bạn đang để nó thành một tham số riêng của `print`.

**Cách sửa:** gõ lại cả dòng:
```python
print("np.linalg.lstsq:     ", np.round(np.linalg.lstsq(A, b, rcond=None)[0], 4))
```
Mẹo kiểm tra: dòng này giống hệt cấu trúc dòng `pinv` phía trên, chỉ thay `np.linalg.pinv(A) @ b` bằng `np.linalg.lstsq(A, b, rcond=None)[0]`.

**Việc tiếp theo, dưới 2 phút:** sửa, lưu, chạy lại. Hai dòng cuối đúng là `np.linalg.lstsq: [1.5 1.6667]` và `A @ x = [3.1667 4.6667 6.1667] so voi b = [3. 5. 6.]`.

## Người học

<local-command-caveat>The command below was run directly in Claude Code, not sent to you as a request, and its output goes straight to the user. It's recorded here as context for later messages.</local-command-caveat>

## Người học

<command-name>/effort</command-name>
            <command-message>effort</command-message>
            <command-args></command-args>

## Người học

<local-command-stdout>Cancelled</local-command-stdout>

## Người học

<local-command-caveat>The command below was run directly in Claude Code, not sent to you as a request, and its output goes straight to the user. It's recorded here as context for later messages.</local-command-caveat>

## Người học

<command-name>/advisor</command-name>
            <command-message>advisor</command-message>
            <command-args></command-args>

## Người học

<local-command-stdout>Advisor disabled</local-command-stdout>

## Người học

<local-command-caveat>The command below was run directly in Claude Code, not sent to you as a request, and its output goes straight to the user. It's recorded here as context for later messages.</local-command-caveat>

## Người học

<command-name>/model</command-name>
            <command-message>model</command-message>
            <command-args></command-args>

## Người học

<local-command-stdout>Set model to `Opus 5.5` and saved as your default for new sessions</local-command-stdout>

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Traceback (most recent call last):
>   File "~/Documents/AI/ai-learning/lessons/01-math-foundations/11-singular-value-decomposition/code/khu_nhieu.py", line 28, in <module>
>     print("np.linalg.lstsq: ", np.linalg.lstsq(A, b, rcont=None)[0], 4)
>                                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
> TypeError: lstsq() got an unexpected keyword argument 'rcont'. Did you mean 'rcond'?
> 
> Nghiem bang SVD:  [1.5    1.6667]
> np.linalg.pinv:  [1.5    1.6667]

## Gia sư

Đã sửa được lỗi 1 (`np.linalg.lstsq`). Dòng 28 vẫn còn 2 lỗi:

**Vị trí:** dòng 28, hiện là:
```python
print("np.linalg.lstsq: ", np.linalg.lstsq(A, b, rcont=None)[0], 4)
```

**Hai chỗ còn sai:**
1. `rcont`: chữ cuối phải là **d**, tức `rcond`. Python cũng đã gợi ý điều này: `Did you mean 'rcond'?`
2. Còn thiếu `np.round(`. Số `4` đang nằm ngoài, nên nếu chỉ sửa lỗi 1, chương trình sẽ in ra một số 4 thừa ở cuối dòng.

**Cách sửa:** xóa cả dòng 28 và dán dòng này vào:
```python
print("np.linalg.lstsq:     ", np.round(np.linalg.lstsq(A, b, rcond=None)[0], 4))
```

**Việc tiếp theo, dưới 2 phút:** dán, lưu, chạy lại. Hai dòng cuối đúng là `np.linalg.lstsq: [1.5 1.6667]` và `A @ x = [3.1667 4.6667 6.1667] so voi b = [3. 5. 6.]`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

>   File "~/Documents/AI/ai-learning/lessons/01-math-foundations/11-singular-value-decomposition/code/khu_nhieu.py", line 28
>     print("np.linalg.lstsq:     ", np.round(np.linalg.lstsq(A, b, rcond=None)[0], 4))print("A @ x= ", np.round(A @ x_svd, 4), "so voi b =", b)
>                                                                                      ^^^^^
> SyntaxError: invalid syntax

## Gia sư

**Vị trí lỗi:** dòng 28 trong `khu_nhieu.py`. Lỗi lần này là `SyntaxError`.

**Nguyên nhân:** khi dán dòng mới, dòng `print("A @ x= ", ...)` bị dính vào **cuối** dòng 28. Python không cho phép viết hai lệnh liền nhau trên cùng một dòng như vậy.
```python
...rcond=None)[0], 4))print("A @ x= ", ...
                      ^ cần xuống dòng ở đây
```

**Cách sửa:** đặt con trỏ ngay trước chữ `print` thứ hai rồi nhấn **Enter**. Kết quả là 2 dòng riêng:
```python
print("np.linalg.lstsq:     ", np.round(np.linalg.lstsq(A, b, rcond=None)[0], 4))
print("A @ x =", np.round(A @ x_svd, 4), "so voi b =", b)
```

**Việc tiếp theo, dưới 2 phút:** tách dòng, lưu, chạy lại. Dòng cuối đúng là `A @ x = [3.1667 4.6667 6.1667] so voi b = [3. 5. 6.]`.

## Người học

roi

## Gia sư

*[công cụ: Bash]*

## Người học

> Nghiem bang SVD:  [1.5    1.6667]
> np.linalg.pinv:  [1.5    1.6667]
> np.linalg.lstsq:      [1.5    1.6667]
> A @ x=  [3.1667 4.6667 6.1667] so voi b = [3. 5. 6.]
> 40988c2 wip: 01-math-foundations/11 khu_nhieu.py
> ## Exercises
> 
> 1. Implement the full SVD from scratch without using power iteration. Instead, compute the eigendecomposition of $A^T A$ to get $V$ and the singular values, then compute $U = A V \Sigma^{-1}$. Compare numerical accuracy with your power iteration version and with NumPy.
> 
> 2. Load … [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> 1000000.0000317252 999974323997.2693
> [1.e+03 1.e+00 1.e-03]
> [1.00000000e+03 1.00000000e+00 1.00000015e-03]

## Gia sư

`khu_nhieu.py` đã chạy đúng hết: cả 3 cách giải đều cho `[1.5, 1.6667]`. Mình đã lưu vào git, commit `40988c2`. **Phần 5 trên 6 xong.**

---

**Phần 6 trên 6: SVD trong thực tế và tổng kết.** Phần này chỉ có lý thuyết, không có code.

**1. Hệ gợi ý phim (recommendation system)**

**Ví dụ đời thường:** bạn bè gợi ý phim cho bạn vì "gu" của hai người giống nhau. Gu của một người thực ra chỉ gồm vài yếu tố ẩn: thích hành động hay tình cảm, phim cũ hay phim mới, nhẹ nhàng hay nặng nề.

Bảng đánh giá **người dùng × phim** có rất nhiều ô trống, vì mỗi người chỉ xem vài phim. SVD hạng thấp phân tách bảng này thành:
- **U:** hồ sơ "gu" của từng người dùng theo các **yếu tố ẩn (latent factors)**;
- **Σ:** mức quan trọng của từng yếu tố;
- **Vᵀ:** hồ sơ của từng phim theo cùng các yếu tố đó.

Dự đoán người A sẽ chấm phim B bao nhiêu điểm = **tích vô hướng** giữa hồ sơ của A và hồ sơ của B (Bài 1). Ô trống được điền bằng bản tái tạo hạng thấp. Cuộc thi Netflix Prize đã làm cách này trở nên nổi tiếng.

**2. LSA (Latent Semantic Analysis), xử lý văn bản**

Áp SVD lên bảng **từ × văn bản** (đếm mỗi từ xuất hiện bao nhiêu lần trong mỗi văn bản). Các từ hay xuất hiện cùng nhau, như "mèo" với "chó" hay "cá" với "biển", sẽ nằm gần nhau trong **không gian khái niệm** chỉ vài chiều.

Đây là "ông tổ" của **word embeddings** (Word2Vec, GloVe), thứ bạn sẽ gặp ở các phase NLP.

**3. Ổn định số học: vì sao nên dùng `np.linalg.svd` thay vì tự tính qua AᵀA**

- **Số điều kiện (condition number)** = σ lớn nhất / σ nhỏ nhất. Con số này đo mức ma trận khuếch đại sai số làm tròn: càng lớn thì càng dễ mất chính xác.
- Tính qua AᵀA thì các σ bị **bình phương**, nên số điều kiện cũng bị bình phương.
- Mình đã thử với một ma trận có σ = [1000, 1, 0.001]:
  - số điều kiện của A khoảng **10⁶**, còn của AᵀA khoảng **10¹²**;
  - `np.linalg.svd` cho σ nhỏ nhất **đúng** là 0.001;
  - đi qua AᵀA thì ra 0.00100000015, **sai từ chữ số thứ 7**.
- Hàm `svd_from_scratch` bạn viết ở Phần 3 đi qua AᵀA, nên nó dùng tốt để học, nhưng **không nên dùng trong thực tế**.

---

**Tổng kết Bài 11:**

| Ý chính | Bạn đã kiểm chứng ở |
|---|---|
| Mọi ma trận = xoay · giãn · xoay (A = UΣVᵀ) | Phần 1, `svd_numpy.py` |
| Giữ k lớp là xấp xỉ tốt nhất; lỗi = √(tổng σ² bị bỏ) | `svd_numpy.py` |
| SVD trên dữ liệu đã căn giữa = PCA | `svd_numpy.py` |
| Nén tốt khi dữ liệu có cấu trúc; chọn k tại khoảng cách giữa tín hiệu và nhiễu | `nen_anh.py`, `khu_nhieu.py` |
| Pseudoinverse giải bài toán bình phương tối thiểu | `khu_nhieu.py` |

**Bài tập của bài gốc (5 bài, mình liệt kê 3 bài tiêu biểu):**
1. SVD qua phân rã riêng của AᵀA, rồi so độ chính xác.
2. Hệ gợi ý phim 10 người × 8 phim, điền ô trống bằng SVD hạng 3.
3. Ma trận nhiễu ở nhiều mức khác nhau: tìm k tốt nhất cho từng mức.

**Việc tiếp theo, dưới 2 phút:** chọn một trong hai:
- **(a)** xem lời giải bài tập;
- **(b)** bỏ qua bài tập, mình ghi chép rồi đóng Bài 11.

Mình chưa chạy: phần hệ gợi ý và LSA chỉ có lý thuyết; mình chưa chạy demo nào cho hai phần này.

## Người học

b
