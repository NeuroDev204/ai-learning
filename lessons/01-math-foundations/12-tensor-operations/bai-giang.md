# Bài giảng: 01-math-foundations/12-tensor-operations

## 1. Mục tiêu bài học
- Nắm vững khái niệm Tensor, Rank (chiều/cấp), Shape (hình dáng) và Strides (bước nhảy ô nhớ).
- Hiểu và sử dụng thành thạo các phép biến đổi hình dáng tensor: `reshape`, `squeeze`, `unsqueeze`, `transpose` / `permute`.
- Hiểu rõ cơ chế Broadcasting (phát sóng tensor) để thực hiện phép toán trên các tensor khác shape.
- Biểu diễn và tính toán các phép toán tensor cơ bản cũng như nâng cao bằng `einsum` (Einstein Summation).

## 2. Ví dụ đời thường & Điểm khác biệt máy tính
- **Scalar (Rank 0):** Một chiếc áo đơn lẻ trong tay — giá trị duy nhất (ví dụ: nhiệt độ $25^\circ\text{C}$). Shape `()`.
- **Vector (Rank 1):** Một hàng áo treo trên sào — 1 chiều dài (ví dụ: giá tiền 5 món đồ). Shape `(5,)`.
- **Matrix (Rank 2):** Một tủ giày dạng lưới có hàng và cột (ví dụ: bảng điểm học sinh - môn học). Shape `(Hàng, Cột)`.
- **3D Tensor (Rank 3):** Một chồng tủ giày nhiều tầng (ví dụ: video gồm các khung hình RGB: `(Số khung hình, Chiều cao, Chiều rộng)`).
- **4D Tensor (Rank 4):** Lô (batch) gồm nhiều video hoặc ảnh màu (ví dụ: batch 32 ảnh RGB: `(Batch=32, Channels=3, Height=224, Width=224)`).
- **Reshape:** Một hộp bánh quy 2 hàng x 6 chiếc (shape `(2, 6)` = 12 chiếc), xếp lại thành 3 hàng x 4 chiếc (shape `(3, 4)` = 12 chiếc).
- **Squeeze & Unsqueeze:** Bóp bỏ lớp hộp bọc ngoài chỉ chứa đúng 1 lớp (`Squeeze`) hoặc nhét thêm vỏ hộp kích thước 1 vào (`Unsqueeze`).
- **Transpose:** Xoay đổi mặt/trục của khối rubik 3D.
- **Broadcasting:** Cộng điểm thưởng của 4 môn học (shape `(4,)`) vào bảng điểm của 3 học sinh (shape `(3, 4)`).

> ⚠️ **Chỗ phép so sánh không còn đúng:** Tủ đồ ngoài đời có các ngăn cố định, còn việc di chuyển bánh/rubik là tác động vật lý. Trong máy tính, tensor thực chất là dải ô nhớ tuyến tính (1D) liên tục. Máy tính dùng **Shape** và **Strides** để ảo hóa dải 1D đó thành nhiều chiều mà không tốn công copy lại dữ liệu trong RAM (trừ khi tensor bị đứt quãng trong bộ nhớ và cần dùng `.contiguous()`).

## 3. Từ vựng & Thuật ngữ
- **Tensor:** Mảng dữ liệu đa chiều với kiểu dữ liệu đồng nhất.
- **Rank (Order):** Số lượng trục (axes) của tensor.
- **Shape:** Tuple liệt kê kích thước dọc theo mỗi trục (ví dụ: `(2, 3, 4)` có tổng số phần tử là $2 \times 3 \times 4 = 24$).
- **Strides:** Số lượng bước nhảy trong bộ nhớ khi dịch chuyển 1 bước dọc theo một trục.
- **Reshape:** Thay đổi shape của tensor giữ nguyên tổng số phần tử (`numel`).
- **Squeeze:** Xóa bỏ các trục có kích thước bằng 1 (`size == 1`).
- **Unsqueeze(dim):** Chèn thêm một trục mới có kích thước bằng 1 tại vị trí chỉ định (`dim`).
- **Transpose / Permute:** Hoán đổi trật tự các trục của tensor.
- **Broadcasting:** Cơ chế tự động kéo giãn/ảo hóa các chiều có kích thước bằng 1 để thực hiện phép toán giữa 2 tensor khác shape.
- **Einsum (Einstein Summation):** Cú pháp viết ngắn gọn các phép toán tensor, dựa trên quy tắc: ký tự xuất hiện vế trái mà không xuất hiện ở vế kết quả sẽ tự động được cộng dồn (summation).

--- 

## 4. Nội dung bài giảng theo thứ tự

### Phần 1: Tensor là gì? Rank, Shape và Strides
- **Khái niệm:** Tensor là ngôn ngữ chung giữa dữ liệu và mô hình trong Deep Learning.
- **Cấp bậc Tensor:**

```mermaid
graph LR
    S["Scalar<br/>rank 0<br/>shape: ()"] --> V["Vector<br/>rank 1<br/>shape: (3,)"]
    V --> M["Matrix<br/>rank 2<br/>shape: (2,3)"]
    M --> T3["3D Tensor<br/>rank 3<br/>shape: (2,2,2)"]
    T3 --> T4["4D Tensor<br/>rank 4<br/>shape: (B,C,H,W)"]
    
    classDef chg stroke:#e9a06b,fill:#3d2e22,color:#f3d3b8;
    class T3,T4 chg;
```

--- 

### Phần 2: Các phép biến đổi hình dáng Tensor
- **Reshape:** Dùng `-1` ở một chiều để tự động tính kích thước còn lại.
- **Squeeze / Unsqueeze:** Thêm/bớt chiều kích thước 1 (hữu ích cho Broadcasting khi cộng bias vào batch).
- **Transpose / Permute:** Chuyển đổi định dạng các trục (ví dụ từ `(Batch, Channels, Height, Width)` sang `(Batch, Height, Width, Channels)`).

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

### Phần 3: Broadcasting (Phát sóng tensor)
- **Nguyên lý:** Tự động kéo giãn "ảo" tensor mà không tốn bộ nhớ thật.
- **Quy tắc ghép cặp (Broadcasting Rules):**
  1. So sánh shape từ phải sang trái (từ cột sang hàng).
  2. Hai chiều tương thích khi chúng **bằng nhau**, hoặc **một trong hai chiều có kích thước bằng 1**.
- **Ví dụ:** Tensor shape `(3, 1)` cộng tensor shape `(4,)` (coi là `(1, 4)`) -> cả hai phồng lên thành shape `(3, 4)`.

--- 

### Phần 4: Viết hàm tính toán Tensor từ đầu bằng `einsum`
- **Quy tắc `einsum`:** Ký tự xuất hiện ở vế đầu vào nhưng biến mất ở vế kết quả sẽ bị cộng dồn (`sum`).
- **Ví dụ:**
  - Nhân ma trận $A_{(m, n)} \times B_{(n, p)}$: `np.einsum('ik,kj->ij', A, B)` (chỉ số `k` bị triệt tiêu nên cộng dồn).
  - Tích ngoài (outer product) $u_{(n)} \times v_{(m)}$: `np.einsum('i,j->ij', u, v)`.

#### Code thực hành tổng hợp (`tensor_ops.py`):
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
