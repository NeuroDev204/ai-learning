def grad(x):
    return 4 * x ** 3 - 6 * x  # dao ham cua x^4 - 3x^2


def descend(x, lr, momentum=0.0, max_steps=10000, tol=1e-6):
    v = 0.0
    for step in range(1, max_steps + 1):
        v = momentum * v - lr * grad(x)
        x = x + v
        if abs(grad(x)) < tol:
            return x, step
    return x, max_steps


start, lr = 0.1, 0.001
x1, n1 = descend(start, lr)
x2, n2 = descend(start, lr, momentum=0.9)
print(f"Khong momentum: x={x1:.4f}  so buoc={n1}")
print(f"Co momentum   : x={x2:.4f}  so buoc={n2}")
print("Day dung: x = +-sqrt(1.5) = +-1.2247")