
#gradient descent tim day
def f(point):
    x, y = point
    return (x -3) ** 2 + (y + 1) ** 2

def gradient(point):
    x, y = point
    return [2 * (x - 3), 2 * (y + 1)]

point = [0.0, 0.0]
lr = 0.1
for step in range (100):
    grad = gradient(point)
    point = [p -lr * g for p, g in zip(point, grad)]
    if step % 10 == 0 or step == 99:
        print(f"step {step:3d} point=({point[0]:.4f}, {point[1]:4f}) f={f(point):.8f}")
assert abs(point[0] - 3) < 1e-6 and abs(point[1] + 1) < 1e-6
print("Hoi tu ve (3, -1)")

