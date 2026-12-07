# dao ham bac hai
def numerical_derivative(f, x, h=1e-4):
    return (f(x + h) - f(x - h)) / (2 * h)
def numerical_second_derivative(f, x, h=1e-4):
    def first(t):
        return numerical_derivative(f, t, h)
    return numerical_derivative(first, x, h)
def cube(x):
    return x ** 3
result = numerical_second_derivative(cube, 2.0)
print(f"f''(2) cua x^3 = {result:.6f} (dung: 6*x =12)")
assert abs(result -12) < 1e-3