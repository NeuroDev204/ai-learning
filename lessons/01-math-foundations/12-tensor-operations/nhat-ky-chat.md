## Người học

dạy tiếp bài 12

## Gia sư

Chào bạn! Chúc mừng chúng ta đã hoàn thành xuất sắc Singular Value Decomposition (SVD). Hôm nay, chúng ta sẽ bước sang bài tiếp theo của nền tảng toán học: **Bài 12 — Phép toán Tensor (Tensor Operations)**. 

Trong Deep Learning, tensor là ngôn ngữ chung giữa dữ liệu và mô hình. Mọi bức ảnh, câu văn, hay trọng số đều nằm trong các tensor. Việc nắm vững hình dáng (shape), chiều (rank), strides và các phép biến đổi tensor sẽ giúp bạn tránh khỏi những lỗi "RuntimeError: shapes cannot be multiplied" kinh điển.

Chúng ta sẽ chia bài này thành các phần nhỏ, học đến đâu thực hành và dừng chờ bạn đến đó nhé!

---

### Phần 1: Tensor là gì? Rank, Shape và Strides

#### 1. Ví dụ đời thường
Hãy tưởng tượng một **tủ đựng quần áo nhiều ngăn**:
* **Scalar (Rank 0 - số vô hướng):** Một chiếc áo đơn lẻ trong tay bạn — không có chiều nào cả, chỉ có một giá trị duy nhất (ví dụ: nhiệt độ phòng $25^\circ\text{C}$). Shape: `()`.
* **Vector (Rank 1 - véc-tơ):** Một hàng áo treo trên sào — có một chiều dài (ví dụ: giá tiền của 5 món đồ). Shape: `(5,)`.
* **Matrix (Rank 2 - ma trận):** Một tủ giày dạng lưới có các hàng và cột (ví dụ: bảng điểm gồm học sinh và môn học). Shape: `(Hàng, Cột)`.
* **3D Tensor (Rank 3):** Một chồng các tủ giày xếp thành nhiều tầng (ví dụ: video gồm các khung hình RGB theo thời gian: `(Số khung hình, Chiều cao, Chiều rộng)`).
* **4D Tensor (Rank 4):** Một lô (batch) gồm nhiều video hoặc nhiều bức ảnh màu (ví dụ: lô 32 bức ảnh màu RGB kích thước $224 \times 224$: `(Batch=32, Channels=3, Height=224, Width=224)`).

> ⚠️ **Chỗ phép so sánh không còn đúng:** Tủ đồ ngoài đời có các ngăn vật lý cố định, nhưng trong máy tính, tensor thực chất chỉ là một dải ô nhớ tuyến tính (1 chiều) liên tục. Máy tính dùng **Shape** và **Strides** (số bước nhảy ô nhớ để sang phần tử tiếp theo trên từng trục) để "ảo hóa" dải 1D đó thành nhiều chiều mà không cần tốn công copy lại dữ liệu!

#### 2. Định nghĩa chính thức
* **Tensor:** Là một mảng dữ liệu đa chiều với kiểu dữ liệu đồng nhất.
* **Rank (Số chiều / Order):** Số lượng trục (axes) của tensor. Ma trận là rank 2, không phải rank của đại số tuyến tính.
* **Shape:** Một tuple liệt kê kích thước dọc theo mỗi trục (ví dụ: `(2, 3, 4)` nghĩa là trục 0 có 2 phần tử, trục 1 có 3, trục 2 có 4; tổng số phần tử là $2 \times 3 \times 4 = 24$).
* **Strides:** Số lượng bước nhảy trong bộ nhớ khi ta dịch chuyển 1 bước dọc theo một trục.

#### 3. Sơ đồ minh họa cấp bậc Tensor

```mermaid
graph LR
    S["Scalar<br/>rank 0<br/>shape: ()"] --> V["Vector<br/>rank 1<br/>shape: (3,)"]
    V --> M["Matrix<br/>rank 2<br/>shape: (2,3)"]
    M --> T3["3D Tensor<br/>rank 3<br/>shape: (2,2,2)"]
    T3 --> T4["4D Tensor<br/>rank 4<br/>shape: (B,C,H,W)"]
    
    classDef chg stroke:#e9a06b,fill:#3d2e22,color:#f3d3b8;
    class T3,T4 chg;
```
*Hình này cho thấy sự tiến hóa từ một con số đơn lẻ lên các mảng đa chiều phục vụ cho thị giác máy tính và NLP.*

---

Bạn hãy đọc kỹ phần 1 này nhé. Khi bạn đã nắm rõ khái niệm Tensor, Rank và Shape, hãy phản hồi lại để chúng ta bước sang **Phần 2: Các phép biến đổi hình dáng (Reshape, Squeeze, Unsqueeze, Transpose)**!

## Người học

tiếp tục

## Gia sư

Bây giờ chúng ta chuyển sang **Phần 2: Các phép biến đổi hình dáng (Reshape, Squeeze, Unsqueeze, Transpose)** — những thao tác cứu cánh khi bạn đối mặt với lỗi không khớp shape trong Transformer hay mạng neural.

---

### Phần 2: Biến đổi hình dáng Tensor

#### 1. Ví dụ đời thường
* **Reshape (Đổi dáng):** Bạn có một hộp bánh quy gồm 2 hàng, mỗi hàng 6 chiếc (shape `(2, 6)` = 12 chiếc). Bạn muốn xếp lại thành 3 hàng, mỗi hàng 4 chiếc (shape `(3, 4)` = 12 chiếc). Tổng số bánh không đổi, chỉ thay đổi cách xếp các hàng.
* **Squeeze & Unsqueeze (Bóp dẹp & Phồng lên):** 
  * *Squeeze:* Lấy một chiếc hộp bọc ngoài mà bên trong chỉ chứa đúng 1 lớp duy nhất (ví dụ shape `(1, 3, 1, 2)`), bạn bóp bỏ các lớp có kích thước bằng 1 đi thành `(3, 2)` cho gọn.
  * *Unsqueeze:* Bạn nhét thêm một lớp vỏ có kích thước 1 vào (ví dụ biến vector `(768,)` thành `(1, 1, 768)`). Thao tác này cực kỳ quan trọng khi bạn muốn cộng một bias `(768,)` vào một batch văn bản `(Batch=16, Seq_len=128, Dim=768)` nhờ cơ chế **Broadcasting**.
* **Transpose / Permute (Hoán vị trục):** Bạn cầm một khối rubik 3D và quay đổi vị trí các mặt (trục) cho nhau (ví dụ từ định dạng ảnh PyTorch `(Batch, Channels, Height, Width)` sang định dạng TensorFlow `(Batch, Height, Width, Channels)`).

> ⚠️ **Chỗ phép so sánh không còn đúng:** Ngoài đời khi xếp lại bánh hay quay rubik, ta phải di chuyển vật lý từng viên bánh hay khối nhỏ. Trong NumPy/PyTorch, `.reshape()` hay `.transpose()` thường chỉ thay đổi **metadata** (shape và strides) mà không hề sao chép lại dữ liệu trong RAM, trừ khi tensor bị đứt quãng trong bộ nhớ (non-contiguous) và cần gọi `.contiguous()` trước khi reshape.

#### 2. Định nghĩa thuật ngữ
* **Reshape:** Thay đổi shape của tensor miễn sao tổng số phần tử (`numel = product of shape`) được giữ nguyên. Dùng `-1` ở một chiều để NumPy tự động tính toán kích thước còn lại.
* **Squeeze:** Xóa bỏ các trục có kích thước bằng 1 (`size == 1`).
* **Unsqueeze(dim):** Chèn thêm một trục mới có kích thước bằng 1 tại vị trí chỉ định (`dim`).
* **Transpose / Permute:** Hoán đổi trật tự các trục của tensor.

#### 3. Minh họa code mẫu (NumPy)
Bạn hãy xem qua đoạn code dưới đây để hình dung cách chúng hoạt động trong Python:

```python
import numpy as np

# 1. Tạo tensor 1D gồm 12 phần tử rồi reshape thành (2, 6)
t = np.arange(12).reshape(2, 6)
print("Shape gốc:", t.shape)  # (2, 6)

# Đổi thành (3, 4) hoặc dùng -1 để tự động tính
r = t.reshape(3, 4)
r_auto = t.reshape(-1, 3)     # Tự tính ra (4, 3)

# 2. Unsqueeze và Squeeze
v = np.array([1, 2, 3])       # shape: (3,)
u = np.expand_dims(v, axis=0) # Tương đương PyTorch v.unsqueeze(0), shape: (1, 3)
s = np.squeeze(u)             # Trở về (3,)

# 3. Transpose (Hoán vị trục)
mat = np.arange(6).reshape(2, 3) # shape: (2, 3)
tr = mat.T                       # Hoặc mat.transpose() thành (3, 2)
```

---

Bây giờ, bạn đã nắm được cách điều khiển hình dáng tensor chưa? Hãy phản hồi để chúng ta tiếp tục sang **Phần 3: Broadcasting (Phát sóng tensor)** và **Phần 4: Viết hàm tính toán Tensor từ đầu (Einsum & Attention)** nhé!

## Người học

tiếp tục

## Gia sư

Hãy tưởng tượng bạn có một ma trận lưu điểm số của 3 học sinh cho 4 môn học, shape là `(3, 4)`. Bây giờ, bạn muốn cộng thêm điểm thưởng cho từng môn, với một mảng chứa 4 điểm thưởng tương ứng, shape là `(4,)`. 

Theo toán học thông thường, cộng hai ma trận khác shape là không hợp lệ. Nhưng NumPy và PyTorch lại cho phép bạn làm điều này một cách tự động nhờ một cơ chế gọi là **Broadcasting** (Phát sóng).

Theo bạn, để cộng được mảng điểm thưởng `(4,)` vào bảng điểm `(3, 4)`, máy tính sẽ ngầm "phóng to" hoặc kéo giãn mảng điểm thưởng đó như thế nào trước khi cộng?

## Người học

chưa biết

## Gia sư

Không sao cả, đây là một quy luật rất thú vị và chúng ta sẽ cùng khám phá nó.

Hãy tưởng tượng bạn lấy mảng điểm thưởng `(4,)` (ví dụ: `[1, 2, 0, 1]`) và **sao chép** nó xuống 3 lần để thành một bảng mới có shape `(3, 4)` trông như thế này:
```text
[1, 2, 0, 1]
[1, 2, 0, 1]
[1, 2, 0, 1]
```
Bây giờ, bảng điểm thưởng này đã có shape `(3, 4)` khớp hoàn toàn với bảng điểm của 3 học sinh. Máy tính sẽ cộng trực tiếp từng phần tử tương ứng với nhau. Điểm đặc biệt là trong Python, việc "sao chép ảo" này diễn ra cực kỳ nhanh trong C/C++ mà không hề tốn bộ nhớ thật để tạo ra bảng mới.

Quy tắc ghép cặp của máy tính (Broadcasting) tuân theo hai bước:
1. So sánh shape từ phải sang trái (từ cột sang hàng).
2. Hai chiều được coi là tương thích nếu chúng bằng nhau, hoặc nếu **một trong hai chiều có kích thước bằng 1**.

Theo bạn, nếu ta có một tensor shape `(3, 1)` cộng với một tensor shape `(4,)`, theo quy tắc so sánh từ phải sang trái ở trên, liệu chúng có hợp lệ để broadcasting với nhau không?

## Người học

có hợp lệ

## Gia sư

Chính xác hoàn toàn! Cả hai sẽ "phồng" lên thành shape `(3, 4)`: mảng `(3, 1)` kéo giãn theo chiều ngang để thành 3 cột, còn mảng `(4,)` tự động thêm một chiều ở đầu thành `(1, 4)` rồi kéo giãn theo chiều dọc xuống 3 hàng.

Bây giờ, chúng ta tiến tới **Phần 4: Viết hàm tính toán Tensor từ đầu bằng `einsum` (Einstein Summation)** — một công cụ cực kỳ gọn gàng được dùng trong mọi thư viện AI để viết các phép nhân ma trận, tích ngoài hay cơ chế Attention.

Cú pháp của `einsum` dựa trên nguyên tắc: **những ký tự nào xuất hiện ở vế trái mà không xuất hiện ở vế kết quả thì sẽ bị tự động cộng dồn (summation) lại**.

Ví dụ, để nhân hai ma trận $A$ (shape `(m, n)`) và $B$ (shape `(n, p)`), ta viết:
`np.einsum('ik,kj->ij', A, B)`
Ở đây chữ `k` xuất hiện ở cả hai ma trận đầu vào nhưng biến mất ở vế kết quả (`ij`), nghĩa là máy tính sẽ lấy hàng nhân cột rồi cộng dồn (`sum`) qua chiều `k` để ra tích ma trận truyền thống.

Theo bạn, nếu ta có một vector $v$ shape `(n,)` và muốn tính tích ngoài (outer product) để ra một ma trận shape `(n, n)` bằng `einsum`, ta sẽ đặt các ký tự chữ cái cho vế đầu vào và vế kết quả như thế nào?

## Người học

tôi chưa biết bạn chỉ tôi đi

## Gia sư

Không sao cả, chúng ta sẽ cùng xem cách `einsum` hoạt động qua ví dụ này nhé.

Để tính tích ngoài (outer product) của hai vector $u$ (shape `(n,)`) và $v$ (shape `(m,)`) thành một ma trận shape `(n, m)`, ta dùng ký hiệu:
`np.einsum('i,j->ij', u, v)`

Ở đây:
* `'i'` đại diện cho chiều của vector $u$.
* `'j'` đại diện cho chiều của vector $v$.
* `->ij` nghĩa là kết quả đầu ra sẽ là sự kết hợp của cả hai chiều `i` và `j` thành một ma trận 2 chiều. Vì không có chữ cái nào lặp lại ở cả hai vế (không có chữ nào bị biến mất), nên sẽ không có phép cộng dồn nào xảy ra, chỉ là ghép cặp mọi phần tử lại với nhau.

Bây giờ, chúng ta sẽ viết một tệp code thực hành tổng hợp các thao tác tensor từ đầu bằng Python/NumPy để bạn có thể gõ và chạy trực tiếp. 

Bạn hãy tạo một thư mục và file tên là `lessons/01-math-foundations/12-tensor-operations/code/tensor_ops.py` (hoặc mở file trong thư mục làm việc của bạn) và gõ đoạn code đầy đủ sau đây vào từng bước:

```python
import numpy as np

# 1. Khởi tạo và xem shape, strides
t = np.arange(12, dtype=np.float32).reshape(3, 4)
print("--- 1. Tensor gốc ---")
print("Shape:", t.shape)
print("Strides:", t.strides)

# 2. Reshape và Transpose
r = t.reshape(4, 3)
print("\n--- 2. Sau khi Reshape (4, 3) ---")
print(r)

tr = t.T
print("\n--- 3. Sau khi Transpose (.T) ---")
print("Shape:", tr.shape)

# 3. Broadcasting
bias = np.array([10, 20, 30, 10], dtype=np.float32) # shape (4,)
broadcasted = t + bias
print("\n--- 4. Sau khi Broadcasting cộng với bias (3, 4) + (4,) ---")
print(broadcasted)

# 4. Einsum (Nhân ma trận và tích ngoài)
a = np.array([[1, 2], [3, 4]], dtype=np.float32)
b = np.array([[5, 6], [7, 8]], dtype=np.float32)

# Nhân ma trận bằng einsum (tương đương a @ b)
matmul_result = np.einsum('ik,kj->ij', a, b)
print("\n--- 5. Kết quả Einsum Matrix Multiplication ---")
print(matmul_result)
```

Bạn hãy tự tay gõ lại đoạn code này vào file, chạy thử và quan sát kết quả in ra màn hình nhé. 

Sau khi bạn đã chạy xong, hãy cho tôi biết: kết quả của phép nhân ma trận `a` và `b` ở phần 5 ra các giá trị là bao nhiêu?

## Người học

---- 1. Tensor goc ----
Shape: (3, 4)
Strides: (16, 4)

---- 2 . Sau khi Reshape (4,3) ----
[[ 0.  1.  2.]
 [ 3.  4.  5.]
 [ 6.  7.  8.]
 [ 9. 10. 11.]]

 --- 3. Sau khi Transpose(.T) ----
Shape: (4, 3)

----- 4 Sau khi broadcasting cong voi bias (3,4) + (4,) ----
[[10. 21. 32. 13.]
 [14. 25. 36. 17.]
 [18. 29. 40. 21.]]

--- 5. ket qua Einsum Matrix Multiplication
[[19. 22.]
 [43. 50.]]

## Gia sư

Tuyệt vời! Bạn đã gõ và chạy chính xác đoạn code, kết quả in ra hoàn toàn chuẩn xác (ví dụ kết quả nhân ma trận ra `[[19., 22.], [43., 50.]]`). 

Bây giờ, chúng ta sẽ làm một vài câu hỏi ôn tập ngắn để củng cố lại toàn bộ kiến thức về tensor:

1. Khi bạn thay đổi shape của một tensor bằng hàm `.reshape()`, dữ liệu trong bộ nhớ RAM có bị sao chép lại hay chỉ có thông tin gì thay đổi?
2. Trong quy tắc Broadcasting, hai kích thước (dimensions) được coi là tương thích để cộng/trừ với nhau khi nào?

Bạn hãy suy nghĩ và trả lời ngắn gọn nhé. Sau khi hoàn thành, hãy gõ đúng hai chữ **"xong bài"** để hệ thống ghi nhận hoàn thành Bài 12 và chuyển sang bài tiếp theo!

## Người học

1 chir cos thoong tin thay dodoir
2 không nhớ

## Gia sư

Rất chính xác ở ý 1: `.reshape()` chỉ thay đổi metadata (thông tin shape và strides) chứ không tốn thời gian hay bộ nhớ để copy lại dữ liệu bên trong. 

Còn ý 2 (Broadcasting): Hai kích thước được coi là tương thích khi xét từ phải sang trái, chúng **bằng nhau** hoặc **một trong hai chiều có kích thước bằng 1**.

Bây giờ chúng ta đã hoàn thành xuất sắc Bài 12 về Tensor Operations! Bạn hãy gõ đúng hai chữ **"xong bài"** để hệ thống ghi nhận kết quả và chuyển sang bài tiếp theo nhé.
