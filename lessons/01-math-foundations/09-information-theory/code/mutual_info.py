import math


def mutual_information(joint_probs, base=2):
    rows = len(joint_probs)
    cols = len(joint_probs[0])

    margin_x = [sum(joint_probs[i][j] for j in range(cols)) for i in range(rows)]
    margin_y = [sum(joint_probs[i][j] for i in range(rows)) for j in range(cols)]

    mi = 0.0
    for i in range(rows):
        for j in range(cols):
            pxy = joint_probs[i][j]
            if pxy > 0:
                mi += pxy * math.log(pxy / (margin_x[i] * margin_y[j])) / math.log(base)
    return mi


independent = [[0.25, 0.25], [0.25, 0.25]]
dependent = [[0.45, 0.05], [0.05, 0.45]]
identical = [[0.5, 0.0], [0.0, 0.5]]

print(f"MI (doc lap):  {mutual_information(independent):.4f} bits")
print(f"MI (lien quan): {mutual_information(dependent):.4f} bits")
print(f"MI (giong het nhau): {mutual_information(identical):.4f} bits")

# hang: troi nang/ mua; cot: khong mang o/mang o
thoi_tiet_o = [[0.40, 0.10], [0.05, 0.45]]
print(f"MI (thoi tiet, mang o): {mutual_information(thoi_tiet_o):.4f} bits")
