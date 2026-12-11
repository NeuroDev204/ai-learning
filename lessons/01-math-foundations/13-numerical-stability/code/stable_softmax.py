import numpy as np


# buoc 1 cai dat sofmax tho ngo (naive softmax - de bi tran so)
def softmax_naive(x: np.ndarray) -> np.ndarray:
    exp_x = np.exp(x)
    return exp_x / np.sum(exp_x, axis=-1, keepdims=True)


# buoc 2 cai dat soft max on dinh (stable softmax - meo tru max)
def softmax_stable(x: np.ndarray) -> np.ndarray:
    # tru gia tri lon nhat tren truc cuoi dung
    max_x = np.max(x, axis=-1, keepdims=True)
    exp_x = np.exp(x - max_x)
    return exp_x / np.sum(exp_x, axis=-1, keepdims=True)


# buoc 3 thu nghiem so sanh khi logits lon
logits = np.array([100.0, 95.0, 90.0], dtype=np.float32)

print("--- KHi logit lon ---")
print(f"Softmax tho ngay: {softmax_naive(logits)}")
print(f"Softmax on dinh: {softmax_stable(logits)}")
