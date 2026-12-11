import numpy as np


def is_close(a, b, esp):
    return abs(a - b) < esp


def softmax_stable(x):
    max_x = np.max(x, axis=-1, keepdims=True)
    exp_x = np.exp(x - max_x)
    return exp_x / np.sum(exp_x, axis=-1, keepdims=True)


def logsumexp_stable(x):
    c = np.max(x, axis=-1, keepdims=True)
    return np.squeeze(c, axis=-1) + np.log(np.sum(np.exp(x - c), axis=-1))


def cross_entropy_stable(logits, target_class):
    return -logits[target_class] + logsumexp_stable(logits)


if __name__ == "__main__":
    logits = np.array([1000.0, 995.0, 990.0], dtype=np.float64)
    print("Softmax stable: ", softmax_stable(logits))
    print("LogSumExp stable: ", logsumexp_stable(logits))
    print("Cross Entropy stable (target=0): ", cross_entropy_stable(logits, target_class=0))
