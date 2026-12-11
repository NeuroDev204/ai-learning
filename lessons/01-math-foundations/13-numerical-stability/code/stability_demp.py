import numpy as np


# buoc 1 ham so sanh2  so thuc an toan bang epsilon
def is_close(a: float, b: float, eps: float = 1e-7) -> bool:
    """
    So sanh 2 so thuc bang khoang cach epsilon
    """
    return abs(a - b) < eps


# buoc 2 thu nghiem so sanh so thuc
x = 0.1 + 0.2
y = 0.3
print(f"So sanh truc tiep (x == y):{x == y}")
print(f"So sanh qua epsilon (is_close(x,y)): {is_close(x, y)}")

# buoc 3 thu nghiem tran so (overflow) voi ham exp
large_val = 89.0
val_f32 = np.exp(np.float32(large_val))
print(f"exp(89) o dang float 32: {val_f32}")

# buoc 4 thu nghiem duoi han
small_val = -100.0
val_underflow = np.exp(np.float32(small_val))
print(f"exp(-100) o dang float32: {val_underflow}")
