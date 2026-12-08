import random


def beta_update(alpha, beta, successes, failures):
    return alpha + successes, beta + failures


def beta_mean(alpha, beta):
    return alpha / (alpha + beta)


def mle(successes, trials):
    return successes / trials


def map_estimate(successes, trials, alpha, beta):
    return (successes + alpha - 1) / (trials + alpha + beta - 2)


def prob_b_better(a_conv, a_n, b_conv, b_n, samples=100_000, seed=0):
    random.seed(seed)
    a_alpha, a_beta = 1 + a_conv, 1 + a_n - a_conv
    b_alpha, b_beta = 1 + b_conv, 1 + b_n - b_conv
    wins = 0
    for _ in range(samples):
        pa = random.betavariate(a_alpha, a_beta)
        pb = random.betavariate(b_alpha, b_beta)
        if pb > pa:
            wins += 1
    return wins / samples


# cap nhat niem tin: bat dau Beta(1,1) thay 7 lan thanh cong, 3 lan that bai
a, b = beta_update(1, 1, 7, 3)
print(f"Sau 10 lan thu: Beta({a}, {b}), trung binh = {beta_mean(a, b):.3f}")
a, b = beta_update(a, b, 5, 5)
print(f"Them 10 lan nua: Beta({a}, {b}), trung binh = {beta_mean(a, b):.3f}")
# 2. MLE va MAP voi 7/10
print(f"MLE            = {mle(7, 10):.3f}")
print(f"MAP Beta(2,2)  = {map_estimate(7, 10, 2, 2):.3f}")
print(f"MAP Beta(50,50)= {map_estimate(7, 10, 50, 50):.3f}")

# 3. A/B test: A 50/1000, B 65/1000
print(f"A mean = {beta_mean(1 + 50, 1 + 950):.3f}")
print(f"B mean = {beta_mean(1 + 65, 1 + 935):.3f}")
p = prob_b_better(50, 1000, 65, 1000)
print(f"P(B tot hon A) = {p:.3f}")
print("Du chac chan (>= 0.95)" if p >= 0.95 else "Chua du chac chan, can them du lieu")
