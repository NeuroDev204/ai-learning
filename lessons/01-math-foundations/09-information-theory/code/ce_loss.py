import math
import random


def softmax(logits):
    max_logit = max(logits)
    exps = [math.exp(z - max_logit) for z in logits]
    total = sum(exps)
    return [e / total for e in exps]


def cross_entropy_loss(true_class, logits):
    probs = softmax(logits)
    return -math.log(probs[true_class])


logits = [2.0, 1.0, 0.1]
loss = cross_entropy_loss(0, logits)
print(f"Softmax: {[round(p, 4) for p in softmax(logits)]}")
print(f"Loss: {loss:.4f} nats")
print(f"Perplexity: {math.exp(loss):.2f}")
print(f"\nDoan bua 3 lop -> perplexity: {math.exp(cross_entropy_loss(0, [0.0, 0.0, 0.0])):.2f}")
print(f"Tu tin dung -> perplexity: {math.exp(cross_entropy_loss(0, [10.0, 0.0, 0.0])):.4f}")

random.seed(42)
n_samples, n_classes = 1000, 3
true_labels = [random.randint(0, n_classes - 1) for _ in range(n_samples)]
model_logits = [[random.gauss(0, 1) for _ in range(n_classes)] for _ in range(n_samples)]
ce_loss = sum(cross_entropy_loss(y, z) for y, z in zip(true_labels, model_logits)) / n_samples
nll = -sum(math.log(softmax(z)[y]) for y, z in zip(true_labels, model_logits)) / n_samples

print(f"\nCross-entropy loss: {ce_loss:.6f}")
print(f"Negative log-likelihood: {nll:.6f}")
print(f"Difference: {abs(ce_loss - nll):.2e}")
