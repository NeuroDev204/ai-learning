import math


def softmax(logits):
    max_logit = max(logits)
    shifted = [z - max_logit for z in logits]
    exps = [math.exp(z) for z in shifted]
    total = sum(exps)
    return [e / total for e in exps]


def log_softmax(logits):
    max_logit = max(logits)
    shifted = [z - max_logit for z in logits]
    log_sum_exp = max_logit + math.log(sum(math.exp(z) for z in shifted))
    return [z - log_sum_exp for z in logits]


def cross_entropy_loss(logits, target_index):
    log_probs = log_softmax(logits)
    return -log_probs[target_index]


logits = [2.0, 1.0, 0.1]
probs = softmax(logits)
print("Softmax:", [round(p, 4) for p in probs], "| tong =", round(sum(probs), 4))
print("Log-softmax:", [round(x, 4) for x in log_softmax(logits)])

big = [1000.0, 1001.0, 1002.0]
print("Softmax logits lon:", [round(p, 4) for p in softmax(big)])
try:
    [math.exp(z) for z in big]
except OverflowError as e:
    print("Khong tru max ->", e)
print("Loss khi dap an la lop 0 (mo hinh tu tin dung):", round(cross_entropy_loss(logits, 0), 4))
print("Loss khi dap an la lop 2 (mo hinh doan sai):  ", round(cross_entropy_loss(logits, 2), 4))

p = 0.01
print("50 tu nhan truc tiep:", p ** 50, "| 500 tu:", p ** 500)
print("50 tu dung log:", round(50 * math.log(p), 2), "| 500 tu:", round(500 * math.log(p), 2))
