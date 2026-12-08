def bayes(prior, likelihood, false_positive_rate):
    evidence = likelihood * prior + false_positive_rate * (1 - prior)
    posterior = likelihood * prior / evidence
    return posterior


if __name__ == "__main__":
    benh = bayes(prior=0.0001, likelihood=0.99, false_positive_rate=0.01)
    print(f"P(benh | duong tinh) = {benh:.4f}")

    rac = bayes(prior=0.3, likelihood=0.05, false_positive_rate=0.001)
    print(f"P(rac | 'lottery') = {rac:.4f}")

    # xet nghiem lan 2: posterior lan 1 thanh prior lan 2
    lan2 = bayes(prior=benh, likelihood=0.99, false_positive_rate=0.01)
    print(f"P(benh | duong tinh 2 lan) = {lan2:.4f}")
