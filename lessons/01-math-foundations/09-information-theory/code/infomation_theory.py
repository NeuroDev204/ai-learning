import math


def information_content(p, base=2):
    if p <= 0 or p >= 1:
        return float('inf') if p <= 0 else 0.0
    return -math.log(p) / math.log(base)


def entropy(probs, base=2):
    return sum(p * information_content(p, base) for p in probs if p > 0)


def cross_entropy(p, q, base=2):
    total = 0.0
    for pi, qi in zip(p, q):
        if pi > 0:
            if qi <= 0:
                return float('inf')
            total += pi * (-math.log(qi) / math.log(base))
    return total


def kl_divergence(p, q, base=2):
    return cross_entropy(p, q, base) - entropy(p, base)


if __name__ == "__main__":
    print(f"Do bat ngo khi tung ra 6: {information_content(1 / 6):.4f} bits")
    print(f"Fair coin entropy:   {entropy([0.5, 0.5]):.4f} bits")
    print(f"Biased coin entropy: {entropy([0.99, 0.01]):.4f} bits")
    print(f"Fair die entropy:    {entropy([1 / 6] * 6):.4f} bits")

    true_dist = [0.7, 0.2, 0.1]
    good_model = [0.6, 0.25, 0.15]
    bad_model = [0.1, 0.1, 0.8]
    print(f"\nEntropy of true dist: {entropy(true_dist):.4f} bits")
    print(f"CE (good model):      {cross_entropy(true_dist, good_model):.4f} bits")
    print(f"CE (bad model):       {cross_entropy(true_dist, bad_model):.4f} bits")
    print(f"KL (good):            {kl_divergence(true_dist, good_model):.4f} bits")
    print(f"KL (bad):             {kl_divergence(true_dist, bad_model):.4f} bits")
    print(f"KL(P||Q) = {kl_divergence(true_dist, bad_model):.4f}, KL(Q||P) = {kl_divergence(bad_model, true_dist):.4f}")
