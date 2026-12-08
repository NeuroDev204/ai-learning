import math
import random


def factorial(n):
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def conditional_probability(p_a_and_b, p_b):
    return p_a_and_b / p_b


def bernoulli_pmf(k, p):
    return p if k == 1 else (1 - p)


def categorical_pmf(k, probs):
    return probs[k]


def poisson_pmf(k, lam):
    return (lam ** k) * math.exp(-lam) / factorial(k)


def uniform_pdf(x, a, b):
    if a <= x <= b:
        return 1.0 / (b - a)
    return 0.0


def normal_pdf(x, mu, sigma):
    coeff = 1.0 / (sigma * math.sqrt(2 * math.pi))
    exponent = -0.5 * ((x - mu) / sigma) ** 2
    return coeff * math.exp(exponent)


def expected_value(values, probabilities):
    return sum(v * p for v, p in zip(values, probabilities))


def variance(values, probabilities):
    mu = expected_value(values, probabilities)
    return sum(p * (v - mu) ** 2 for v, p in zip(values, probabilities))


def sample_beroulli(p, n=1):
    return [1 if random.random() < p else 0 for _ in range(n)]


def sample_categorical(probs, n=1):
    cumulative = []
    total = 0
    for p in probs:
        total += p
        cumulative.append(total)
    samples = []
    for _ in range(n):
        r = random.random()
        for i, c in enumerate(cumulative):
            if r <= c:
                samples.append(i)
                break
    return samples


def sample_normal_box_muller(mu, sigma, n=1):
    samples = []
    for _ in range(n):
        u1 = random.random()
        u2 = random.random()
        z = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
        samples.append(mu + sigma * z)
    return samples


def demonstrate_clt(dist_fn, n_samples, n_averages):
    averages = []
    for _ in range(n_averages):
        samples = [dist_fn() for _ in range(n_samples)]
        averages.append(sum(samples) / len(samples))
    return averages


def text_histogram(values, bins=10):
    lo, hi = min(values), max(values)
    width = (hi - lo) / bins
    counts = [0] * bins
    for v in values:
        i = min(int((v - lo) / width), bins - 1)
        counts[i] += 1
    for i, c in enumerate(counts):
        print(f"{lo + i * width:5.2f} | {'#' * (c // 20)}")


if __name__ == "__main__":
    print(f"P(K | la hinh) = {conditional_probability(4 / 52, 12 / 52):.4f}")
    print(f"Bernoulli P(1), p=0.7: {bernoulli_pmf(1, 0.7)}")
    print(f"Categorical P(meo): {categorical_pmf(0, [0.7, 0.2, 0.1])}")
    print(f"Poisson P(k=2), lam=3: {poisson_pmf(2, 3):.4f}")
    print(f"Uniform pdf(0.5) tren [0, 2]: {uniform_pdf(0.5, 0, 2)}")
    print(f"Normal pdf(0), mu=0, sigma=1: {normal_pdf(0, 0, 1):.4f}")
    print(f"Normal pdf(0), mu=0, sigma=0.1: {normal_pdf(0, 0, 0.1):.4f}  (>1 van hop le)")

    die_values = [1, 2, 3, 4, 5, 6]
    die_probs = [1 / 6] * 6
    mu = expected_value(die_values, die_probs)
    var = variance(die_values, die_probs)
    print(f"Xuc xac: E[X] = {mu:.4f}, Var(X) = {var:.4f}, SD = {var ** 0.5:.4f}")

    random.seed(0)
    coins = sample_beroulli(0.7, 10000)
    print(f"Bernoulli p=0.7, ti le so 1: {sum(coins) / len(coins):.4f}")
    picks = sample_categorical([0.7, 0.2, 0.1], 10000)
    print(f"Categorical: meo={picks.count(0)}, cho={picks.count(1)}, chim={picks.count(2)}")
    heights = sample_normal_box_muller(165, 7, 10000)
    m = sum(heights) / len(heights)
    sd = (sum((h - m) ** 2 for h in heights) / len(heights)) ** 0.5
    trong_2sd = sum(1 for h in heights if abs(h - m) <= 2 * sd) / len(heights)
    print(f"Normal(165, 7): mean={m:.2f}, sd={sd:.2f}, trong +-2sd: {trong_2sd:.1%}")

    die = lambda: random.randint(1, 6)
    print("\nTrung binh cua 1 vien xuc xac (phang):")
    text_histogram(demonstrate_clt(die, 1, 2000), bins=6)
    print("Trung binh cua 30 vien xuc xac (hinh chuong):")
    text_histogram(demonstrate_clt(die, 30, 2000))
