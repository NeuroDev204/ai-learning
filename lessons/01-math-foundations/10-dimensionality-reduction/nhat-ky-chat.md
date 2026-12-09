## Gia sư

**Bài 10: Giảm chiều dữ liệu (Dimensionality Reduction)**, khoảng 90 phút. Mình đã tạo thư mục `lessons/01-math-foundations/10-dimensionality-reduction/`.

**Mục tiêu (4 việc):**
1. Tự viết **PCA**: căn giữa dữ liệu, tính ma trận hiệp phương sai, tìm vector riêng (Bài 3), rồi chiếu dữ liệu.
2. Chọn số chiều cần giữ bằng tỉ lệ phương sai giải thích được (explained variance ratio).
3. Biết khi nào dùng PCA, khi nào dùng t-SNE hoặc UMAP để vẽ dữ liệu lên 2D.
4. Kernel PCA: tách dữ liệu có dạng cong, thứ mà PCA thường không làm được.

---

**Phần 1 trên 5: Vì sao cần giảm chiều?**

**Ví dụ đời thường:** một ảnh chữ số viết tay 28×28 có **784 điểm ảnh**, tức 784 con số. Nhưng để mô tả một chữ "7", bạn chỉ cần vài thông tin: nét nghiêng bao nhiêu, gạch ngang dài bao nhiêu, nét chữ đậm hay mảnh. Phần lớn 784 con số là **thừa**: các điểm ảnh cạnh nhau gần như luôn giống nhau, và phần viền thì luôn trắng.

**Giảm chiều** là tìm ra vài con số "cốt lõi" đó, ví dụ nén từ 784 xuống 50, hay xuống 2 để vẽ lên giấy, mà vẫn giữ được cấu trúc quan trọng.

**"Lời nguyền số chiều" (curse of dimensionality):** khi số chiều tăng, có 3 thứ hỏng đi:
1. **Khoảng cách mất ý nghĩa.** Trong 1000 chiều, mọi cặp điểm ngẫu nhiên cách nhau gần như **bằng nhau**. Thuật toán "tìm hàng xóm gần nhất" không còn phân biệt được điểm nào gần, điểm nào xa.
2. **Thể tích dồn hết ra các góc.** Một khối lập phương trong 100 chiều có 2¹⁰⁰ góc. Gần như toàn bộ thể tích nằm ở rìa, phần giữa gần như trống rỗng.
3. **Cần lượng dữ liệu tăng theo cấp số mũ.** Muốn giữ cùng mật độ điểm khi đi từ 2 chiều lên 20 chiều, bạn cần nhiều dữ liệu hơn **10¹⁸ lần**. Không bao giờ có đủ dữ liệu như vậy.

---

**PCA (Principal Component Analysis, phân tích thành phần chính): ý tưởng**

**Ví dụ đời thường:** chụp ảnh một chiếc bút chì đặt nghiêng trên bàn.
- Chụp **dọc theo thân bút**: ảnh cho thấy rõ chiếc bút dài bao nhiêu. Đây là hướng có nhiều thông tin nhất.
- Chụp **từ đầu bút**: chỉ thấy một chấm nhỏ, mất gần hết thông tin.

PCA tự tìm **góc chụp tốt nhất**: hướng mà dữ liệu **trải rộng nhất**, tức có phương sai lớn nhất (Bài 6).

**Các bước:**
1. **Căn giữa (center):** trừ đi giá trị trung bình của từng cột, để đám mây dữ liệu có tâm ở gốc tọa độ.
2. **Tính ma trận hiệp phương sai (covariance):** cho biết các đặc trưng thay đổi cùng nhau thế nào. Ví dụ, chiều cao tăng thì cân nặng thường cũng tăng.
3. **Tìm vector riêng của ma trận hiệp phương sai.** Đây là phần Bài 3 đã nói trước: "PCA = vector riêng".
   - Vector riêng là **các hướng chính** (principal components).
   - Trị riêng cho biết dữ liệu trải rộng **bao nhiêu** theo mỗi hướng.
4. **Sắp xếp** các hướng theo trị riêng, từ lớn tới nhỏ.
5. **Chiếu:** giữ k hướng đầu, bỏ các hướng còn lại.

**Thành phần thứ nhất (PC1)** là hướng dọc thân bút chì. **PC2** vuông góc với PC1 và là hướng có độ trải rộng lớn thứ hai. Bỏ PC2 đi thì chỉ mất rất ít thông tin.

**Việc tiếp theo, dưới 2 phút:** nhắn "tiếp" để sang Phần 2: hiệp phương sai là gì, và gõ code PCA bước đầu.

## Người học

tiếp

## Gia sư

*[công cụ: Bash]*

## Người học

> ## Build It
> 
> The TypeScript port is in `code/dim_reduction.ts`. The MNIST demos need scikit-learn, so they run in Python only.
> 
> ```bash
> python3 code/dim_reduction.py
> npx tsx code/dim_reduction.ts
> ```
> 
> ### Step 1: PCA from scratch
> 
> ```python
> import numpy as np
> 
> class PCA:
>     def __init__(self, n_components):
>         self.n_components = n_components
>         self.components = None
>         self.mean = None
>         self.eigenvalues = None
>         self.explained_variance_ratio_ = None
> 
>     def fit(se… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> ~/Documents/AI/ai-learning/.venv/bin/python3
> .venv/bin/python
> .venv/bin/python3
> Original shape: (500, 3)
> Reduced shape:  (500, 2)
> Explained variance ratios: [0.59004014 0.40926775]
> Total variance captured: 0.9993

## Gia sư

**Phần 2 trên 5: Hiệp phương sai và code PCA**

**Hiệp phương sai (covariance):** cho biết hai đặc trưng **thay đổi cùng nhau** thế nào.
- **Dương:** cái này tăng thì cái kia thường tăng. Ví dụ chiều cao và cân nặng.
- **Âm:** cái này tăng thì cái kia thường giảm. Ví dụ số giờ chơi game và điểm thi.
- **Gần 0:** không liên quan. Ví dụ chiều cao và tháng sinh.

**Ma trận hiệp phương sai:** với d đặc trưng thì có ma trận d×d. Ô `[i][j]` là hiệp phương sai giữa đặc trưng i và đặc trưng j. Đường chéo chính chứa phương sai của từng đặc trưng (Bài 6).

Ma trận này **đối xứng**: ô [i][j] = ô [j][i]. Các vector riêng của nó **vuông góc** với nhau, nên chúng tạo thành một hệ trục mới, xoay so với hệ trục cũ (Bài 3).

---

**Dữ liệu thử:** 500 điểm trong **3 chiều**, nhưng thực chất chỉ có **2 chiều thật**:
- `x1` và `x2` tạo thành một vòng tròn, cộng thêm chút nhiễu.
- `x3 = 0.5·x1 + 0.3·x2` cộng nhiễu rất nhỏ. Cột này **gần như tính được hoàn toàn** từ hai cột kia, nên là thông tin thừa.

PCA phải tự phát hiện được: giữ 2 chiều là đủ.

Tạo file `lessons/01-math-foundations/10-dimensionality-reduction/code/pca.py`:

```python
import numpy as np


class PCA:
    def __init__(self, n_components):
        self.n_components = n_components
        self.components = None
        self.mean = None
        self.eigenvalues = None
        self.explained_variance_ratio_ = None

    def fit(self, X):
        self.mean = np.mean(X, axis=0)
        X_centered = X - self.mean

        cov_matrix = np.cov(X_centered, rowvar=False)

        eigenvalues, eigenvectors = np.linalg.eigh(cov_matrix)

        sorted_idx = np.argsort(eigenvalues)[::-1]
        eigenvalues = eigenvalues[sorted_idx]
        eigenvectors = eigenvectors[:, sorted_idx]

        self.components = eigenvectors[:, :self.n_components].T
        self.eigenvalues = eigenvalues[:self.n_components]
        total_var = np.sum(eigenvalues)
        self.explained_variance_ratio_ = self.eigenvalues / total_var

        return self

    def transform(self, X):
        X_centered = X - self.mean
        return X_centered @ self.components.T

    def fit_transform(self, X):
        self.fit(X)
        return self.transform(X)


if __name__ == "__main__":
    np.random.seed(42)
    n_samples = 500

    t = np.random.uniform(0, 2 * np.pi, n_samples)
    x1 = 3 * np.cos(t) + np.random.normal(0, 0.2, n_samples)
    x2 = 3 * np.sin(t) + np.random.normal(0, 0.2, n_samples)
    x3 = 0.5 * x1 + 0.3 * x2 + np.random.normal(0, 0.1, n_samples)

    X_synthetic = np.column_stack([x1, x2, x3])

    pca = PCA(n_components=2)
    X_reduced = pca.fit_transform(X_synthetic)

    print(f"Original shape: {X_synthetic.shape}")
    print(f"Reduced shape:  {X_reduced.shape}")
    print(f"Explained variance ratios: {pca.explained_variance_ratio_}")
    print(f"Total variance captured: {sum(pca.explained_variance_ratio_):.4f}")
```

**Giải thích `fit`, khớp với 5 bước ở Phần 1:**
- **Bước 1, căn giữa:** `np.mean(X, axis=0)` tính trung bình **theo từng cột**. `axis=0` nghĩa là gom dọc theo các hàng, nên mỗi cột cho ra một giá trị.
- **Bước 2, hiệp phương sai:** `np.cov(..., rowvar=False)` tính ma trận hiệp phương sai. `rowvar=False` báo cho NumPy biết **mỗi cột** là một đặc trưng.
- **Bước 3, vector riêng:** `np.linalg.eigh` là bản dành cho ma trận đối xứng của `eig` (Bài 3), nhanh và chính xác hơn. Nó trả trị riêng theo thứ tự **tăng dần**.
- **Bước 4, sắp xếp:**
  - `np.argsort(...)` trả về **thứ tự chỉ số** để sắp xếp tăng dần.
  - `[::-1]` đảo ngược thứ tự đó để thành giảm dần.
  - `eigenvectors[:, sorted_idx]` sắp xếp lại các **cột**, vì vector riêng nằm theo cột (Bài 3).
- **Bước 5, giữ k hướng:**
  - `[:, :self.n_components]` lấy k cột đầu.
  - `.T` chuyển vị để mỗi **hàng** là một hướng chính.
- `explained_variance_ratio_` = trị riêng của từng hướng chia cho tổng mọi trị riêng, tức tỉ lệ phương sai mà mỗi hướng giữ lại.
- `return self` cho phép viết nối tiếp, ví dụ `PCA(2).fit(X).transform(X)`.

**Giải thích `transform`:**
- Dùng **cùng giá trị trung bình** đã học ở `fit` để căn giữa dữ liệu mới.
- `@ self.components.T` chiếu lên các hướng chính. Kết quả có cỡ (500×3) @ (3×2) = **500×2**.

**Giải thích phần thử:**
- `np.random.normal(0, 0.2, n)` tạo n số nhiễu nhỏ theo phân phối chuẩn.
- `np.column_stack` ghép 3 cột thành một ma trận 500×3.

**Kết quả mong đợi** (mình đã chạy thử):
```
Original shape: (500, 3)
Reduced shape:  (500, 2)
Explained variance ratios: [0.59004014 0.40926775]
Total variance captured: 0.9993
```

**Đọc kết quả:** giữ 2 hướng thì vẫn còn **99.93%** thông tin. Cột `x3` thừa đúng như dự đoán, nên bỏ đi gần như không mất gì.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 pca.py` trong thư mục `code/`, rồi nhắn "xong".

## Người học

This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.


Summary:
1. Primary Request and Intent:
   - The user asked to keep teaching from PROGRESS.md in the ai-learning repo. This is a Vietnamese tutoring repo for "AI Engineering from Scratch", with the curriculum in the `upstream/` submodule.
   - Follow the project CLAUDE.md:
     - Teach in Vietnamese, detailed, for a beginner. Keep English terms and explain them.
     - Order for each new concept: everyday example first, then the definition, then code.
     - Show full code in chat, in small steps, so the learner types it into `lessons/<id>/code/`. Do not write the learner's files for them.
     - Run the learner's code and compare with expected output.
   - Steps to close a lesson:
     1. Write `bai-giang.md`, `ghi-chu.md` and `on-tap.md`.
     2. Run `python3 scripts/progress.py done <id>`.
     3. Export the chat with `python3 scripts/export_chat.py <transcript.jsonl> lessons/<id>/nhat-ky-chat.md <since>`.
     4. Redact the machine name with `sed -i 's/user@host/user@host/g'`.
     5. Check `git diff --cached` for private data.
     6. Commit and push.
   - Security rules (verbatim from CLAUDE.md):
     - "Không commit `.env`, API key, email hay thông tin cá nhân."
     - "Không sửa `upstream/`."
     - "Kiểm tra `git diff --cached` không có key, email hay dữ liệu riêng tư (**repo công khai**)."
     - The user's email (private) must never be exposed.
   - Global output style (ADHD):
     - Lead with the answer or next action. Number multi-step work.
     - End every reply with one next action doable in under 2 minutes. Restate progress ("Phần X trên 5 xong").
     - Lists capped at 5 items. Errors stated as location, cause, fix.
     - No preamble or closers.
     - Confirm before destructive actions. After 3 failed fixes, stop and name the doubtful assumption.
   - Learner preferences, saved in memory `learner-skips-check-questions.md`:
     - No check or review questions; give the answers inline and move on.
     - For exercises, offer (a) xem lời giải / (b) bỏ qua. The learner usually skips them.

2. Key Technical Concepts:
   - Lessons covered: matrices (Matrix class, matmul, determinant, inverse); transformations (rotation, scale, shear, reflection, composition, eigenvalues); chain rule and reverse-mode autodiff (Value class, topological sort, MLP on XOR, gradient checking); probability (PMF/PDF, distributions, E/Var, sampling, CLT, softmax, log-softmax, cross-entropy); Bayes (posterior, Naive Bayes with Laplace smoothing, MLE/MAP, Beta conjugate, A/B test); information theory (entropy, cross-entropy, KL, perplexity, CE = NLL, mutual information, label smoothing).
   - Current lesson 10: curse of dimensionality, PCA (center, covariance, `eigh`, sort, project), explained variance ratio, t-SNE, UMAP, kernel PCA, reconstruction error.
   - Environment:
     - `python3` is `.venv/bin/python3` and has NumPy.
     - scikit-learn is NOT installed. PyTorch is NOT installed. Ask before installing either.
     - Git identity is not configured. Commit with: `git -c user.name="$(git log -1 --format=%an)" -c user.email="$(git log -1 --format=%ae)" commit -qm "..."`.

3. Files and Code Sections:
   - `PROGRESS.md`: the first line holds the current lesson. It is now `01-math-foundations/10-dimensionality-reduction`.
   - Finished lessons 01–09 under `lessons/01-math-foundations/` all have notes and code pushed.
     - Lesson 09's code: `infomation_theory.py` (misspelled name, never renamed), `ce_loss.py`, `mutual_info.py`. Last lesson commit: 14647c6.
   - `lessons/01-math-foundations/10-dimensionality-reduction/`: scaffolded and empty except template files. Lesson start time is 2026-12-09T04:05:53Z, used as `since` for the chat export.
   - Upstream source: `upstream/phases/01-math-foundations/10-dimensionality-reduction/docs/en.md` (391 lines). Code there: `dim_reduction.py`, `.ts`, `.jl`.
   - PCA code tested in the scratchpad (`~/.claude-tmp/claude-1000/s/732689411374/scratchpad/pca.py`), to be shown to the learner next:
     ```python
     import numpy as np

     class PCA:
         def __init__(self, n_components):
             self.n_components = n_components
             self.components = None
             self.mean = None
             self.eigenvalues = None
             self.explained_variance_ratio_ = None

         def fit(self, X):
             self.mean = np.mean(X, axis=0)
             X_centered = X - self.mean

             cov_matrix = np.cov(X_centered, rowvar=False)

             eigenvalues, eigenvectors = np.linalg.eigh(cov_matrix)

             sorted_idx = np.argsort(eigenvalues)[::-1]
             eigenvalues = eigenvalues[sorted_idx]
             eigenvectors = eigenvectors[:, sorted_idx]

             self.components = eigenvectors[:, :self.n_components].T
             self.eigenvalues = eigenvalues[:self.n_components]
             total_var = np.sum(eigenvalues)
             self.explained_variance_ratio_ = self.eigenvalues / total_var

             return self

         def transform(self, X):
             X_centered = X - self.mean
             return X_centered @ self.components.T

         def fit_transform(self, X):
             self.fit(X)
             return self.transform(X)

     if __name__ == "__main__":
         np.random.seed(42)
         n_samples = 500

         t = np.random.uniform(0, 2 * np.pi, n_samples)
         x1 = 3 * np.cos(t) + np.random.normal(0, 0.2, n_samples)
         x2 = 3 * np.sin(t) + np.random.normal(0, 0.2, n_samples)
         x3 = 0.5 * x1 + 0.3 * x2 + np.random.normal(0, 0.1, n_samples)

         X_synthetic = np.column_stack([x1, x2, x3])

         pca = PCA(n_components=2)
         X_reduced = pca.fit_transform(X_synthetic)

         print(f"Original shape: {X_synthetic.shape}")
         print(f"Reduced shape:  {X_reduced.shape}")
         print(f"Explained variance ratios: {pca.explained_variance_ratio_}")
         print(f"Total variance captured: {sum(pca.explained_variance_ratio_):.4f}")
     ```
     Verified output:
     ```
     Original shape: (500, 3)
     Reduced shape:  (500, 2)
     Explained variance ratios: [0.59004014 0.40926775]
     Total variance captured: 0.9993
     ```
   - Upstream Steps 3–5 need sklearn: MNIST via `fetch_openml` (network download), comparison with `SklearnPCA`, t-SNE, and UMAP (`umap-learn`). The "Use It" section is PCA + LogisticRegression.
   - Upstream exercises: `inverse_transform` with reconstruction error; t-SNE perplexity 5/30/100; `make_classification` with 5 informative features.

4. Errors and fixes:
   - The learner's errors were mostly copying the adjacent line or a similar block by mistake. Examples:
     - `shearing_2d` typed with the body of `scaling_2d`.
     - `reflection_y` typed as `[[-1,0],[0,-1]]`.
     - `def matmul` given the body of `__matmul__`.
     - `row[j+1]` missing the `:` slice.
     - `total += 0` instead of `total += p`.
     - `(h - m) ** 2` in place of `1` when counting.
     - `probs` instead of `prob` in a print.
     - `log_softmax(logits)` instead of `softmax(big)`.
     - Forgot to save the file.
     - Fix each time: state the line, the cause and the corrected line.
   - My own mistake: in lesson 05 I gave expected value `-0.6501` without running it. The correct value is `-0.79`, confirmed numerically. I acknowledged it. Lesson: always run code before giving expected numbers. Since then I test every snippet in the scratchpad first.
   - `rtk` output condensing elided file bodies (`...`). Workaround: `python3 -c "l=open(p).read().splitlines(); print('\n'.join(l[a:b]))"`.
   - Git commit failed for lack of identity. Fixed with `-c user.name/email` taken from the last commit.
   - GateGuard hook blocks the first Bash call and memory-file writes until facts are stated. I stated the facts, then retried.
   - Chat logs contained `user@host`. Redacted to `user@host` before every commit.

5. Problem Solving:
   - `show_top_words` (lesson 07) was changed to sort with `key=lambda x: (-x[1], x[0])` so the order of ties is stable between runs.
   - `text_histogram` (lesson 06) draws charts with `#` in the terminal, since matplotlib is not used.
   - Lessons 04, 07 and 08 were completed on another machine. A pull is done whenever the user asks.

6. All user messages:
   - "/superpowers:brainstorming tiếp tục dạy tôi với progress.md đi"
   - "xong" (many times, after typing code)
   - "tôi chưa hiểu phần gợi ý số 2 của bạn"
   - "bạn hãy đưa ra lời giải của bài tập này cho tôi xem"
   - "b" (chose solutions or skip, several times)
   - "bỏ qua câu hỏi"
   - "học tiếp" / "hoc tiep" (several times)
   - "e1 tới [0,1], e2 tới [-1,0], xoay 90 độ"
   - "co giãn, diện tích thành 9"
   - Pasted terminal outputs of program runs.
   - "da ra [0],[0]"
   - "giong nahu"
   - "có giống"
   - "da xong"
   - "cứ bỏ qua phần câu hỏi đi"
   - "đẩy hết lên git"
   - "pull code mới về sau đó dạy tiếp"
   - "tiep" / "tiếp" (several times)
   - Pasted output, then: "kết quả sai"
   - "bo qua bai tap"
   - "push quá trình hiện tại lên git"
   - "kéo code mới về rồi dạy tiếp"

7. Pending Tasks:
   - Continue teaching lesson 10 (`01-math-foundations/10-dimensionality-reduction`) through to completion:
     - Part 2: covariance and PCA code.
     - Explained variance and choosing k.
     - t-SNE/UMAP and kernel PCA concepts.
     - Ask before installing scikit-learn for the MNIST steps.
     - Exercises: offer view solutions or skip.
     - Close the lesson: notes, `progress.py done`, export chat with since `2026-12-09T04:05:53Z`, redact, check the diff, commit, push.

8. Current Work:
   - Lesson 10, Part 1 was taught: curse of dimensionality and PCA intuition (pencil-photo analogy, 5 steps).
   - The user replied "tiếp".
   - I read the upstream Build It section, confirmed sklearn is not installed, and test-ran the PCA class plus the synthetic 3D demo in the scratchpad. Output: ratios `[0.59004014 0.40926775]`, total `0.9993`.
   - I was about to send the Part 2 message:
     - explain covariance (everyday example: height and weight move together) and why the covariance matrix's eigenvectors are the principal directions;
     - present the PCA code above for the learner to type into `lessons/01-math-foundations/10-dimensionality-reduction/code/pca.py`, with line-by-line explanation (`np.mean(axis=0)`, `np.cov(rowvar=False)`, `np.linalg.eigh` for symmetric matrices, `argsort[::-1]`, `components` as rows, `transform` = centered @ components.T);
     - include the verified expected output;
     - point out that x3 depends on x1 and x2, so 3D compresses to 2D while keeping 99.93% of the variance.

9. Optional Next Step:
   - Send the "Phần 2 trên 5" message for lesson 10 with the covariance explanation and the tested PCA code, ending with a next action under 2 minutes ("gõ, lưu, chạy `python3 pca.py` trong thư mục `code/`, rồi nhắn 'xong'").
   - This follows directly from the user's last message "tiếp", after my Part 1 message that ended with: "**Việc tiếp theo, dưới 2 phút:** nhắn "tiếp" để sang Phần 2: hiệp phương sai là gì, và gõ code PCA bước đầu."
   - Later, before the MNIST/t-SNE steps, ask whether to install scikit-learn (and note the MNIST download), since it is not installed.

If you need specific details from before compaction (like exact code snippets, error messages, or content you generated), read the full transcript at: ~/.claude/projects/-home-neuro-Documents-AI-ai-learning/af0568a9-b838-4a9f-8752-4af765bccb73.jsonl
Continue the conversation from where it left off without asking the user any further questions. Resume directly — do not acknowledge the summary, do not recap what was happening, do not preface with "I'll continue" or similar. Pick up the last task as if the break never happened.

The messages after this summary are the most recent messages from before compaction, kept verbatim. The summary was written without seeing them, so something it says has not happened yet may already have happened in them.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> AM lessons/01-math-foundations/09-information-theory/code/pca.py
> ?? lessons/01-math-foundations/10-dimensionality-reduction/
> lessons/01-math-foundations/09-information-theory/code/:
> ce_loss.py
> infomation_theory.py
> mutual_info.py
> pca.py
> 
> lessons/01-math-foundations/10-dimensionality-reduction/code/:
> == lessons/01-math-foundations/09-information-theory/code/pca.py
> Original shape: (500, 3)
> Reduced shape: (500, 2)
> Explained variance ratios: [0.59004014 0.40926775]
> Total variance captured: 0.9993

## Gia sư

*[công cụ: Bash]*

## Người học

> AM lessons/01-math-foundations/10-dimensionality-reduction/code/pca.py
> ?? lessons/01-math-foundations/10-dimensionality-reduction/bai-giang.md
> ?? lessons/01-math-foundations/10-dimensionality-reduction/code/.gitkeep
> ?? lessons/01-math-foundations/10-dimensionality-reduction/ghi-chu.md
> ?? lessons/01-math-foundations/10-dimensionality-reduction/nhat-ky-chat.md
> ?? lessons/01-math-foundations/10-dimensionality-reduction/on-tap.md
> k= 1  tich luy = 0.6426  #########################
> k= 2  tich luy = 0.… [đã cắt]

## Gia sư

Code PCA của bạn chạy đúng, các số khớp tới từng chữ số: `[0.59004014 0.40926775]`, tổng `0.9993`.

**Lỗi vị trí file:** bạn lưu `pca.py` vào thư mục của Bài 9 (`09-information-theory/code/`). Mình đã chuyển nó sang đúng chỗ là `10-dimensionality-reduction/code/pca.py` bằng `git mv`, nội dung không đổi.

**Phần 2 trên 5 xong.**

---

**Phần 3 trên 5: Nên giữ bao nhiêu chiều (k), và tái tạo lại dữ liệu**

**Ví dụ đời thường:** nén ảnh JPEG. Nén càng mạnh thì file càng nhỏ nhưng ảnh càng mờ. Bạn chọn mức nén sao cho mắt người **gần như không thấy khác biệt**. Chọn k trong PCA cũng là đánh đổi như vậy.

**Cách chọn k phổ biến:** cộng dồn tỉ lệ phương sai (`explained_variance_ratio_`) từ hướng thứ nhất trở đi, rồi dừng khi đạt **95%**.

**Tái tạo (reconstruction):** đi ngược từ k chiều về số chiều ban đầu:
```
X_back = Z @ components + mean
```
- `Z` là dữ liệu đã nén, cỡ n×k. `components` có cỡ k×d. Nhân lại ra n×d.
- Cộng lại `mean` vì lúc nén ta đã trừ nó đi.
- **Lỗi tái tạo (reconstruction error)** = trung bình bình phương chênh lệch giữa `X` và `X_back`. Lỗi càng nhỏ thì nén càng ít mất thông tin.

**Dữ liệu thử:** 10 cột, nhưng thực chất được trộn từ **3 nguồn thật** cộng chút nhiễu. PCA phải phát hiện ra con số 3.

Tạo file `code/chon_k.py` (cùng thư mục với `pca.py`):

```python
import numpy as np
from pca import PCA

np.random.seed(0)
n = 300
z = np.random.normal(0, 1, (n, 3))          # 3 chieu that
mix = np.random.normal(0, 1, (3, 10))       # tron thanh 10 cot
X = z @ mix + np.random.normal(0, 0.1, (n, 10))

full = PCA(n_components=10).fit(X)
cum = np.cumsum(full.explained_variance_ratio_)
for k, c in enumerate(cum, 1):
    print(f"k={k:2d}  tich luy = {c:.4f}  " + "#" * int(c * 40))

k95 = int(np.argmax(cum >= 0.95)) + 1
print(f"So chieu can de giu 95%: {k95}")

for k in [1, 2, 3, 5]:
    p = PCA(n_components=k).fit(X)
    Z = p.transform(X)
    X_back = Z @ p.components + p.mean
    err = np.mean((X - X_back) ** 2)
    print(f"k={k}: loi tai tao (MSE) = {err:.4f}")
```

**Giải thích:**
- `np.random.normal(0, 1, (n, 3))` tạo ma trận 300×3 gồm các số ngẫu nhiên. Đây là 3 nguồn thông tin thật.
- `z @ mix` có cỡ (300×3) @ (3×10) = 300×10. Phép nhân này "trộn" 3 nguồn thành 10 cột. Mỗi cột là một tổ hợp của 3 nguồn, giống phép biến đổi ở Bài 3.
- `np.cumsum` là **tổng tích lũy (cumulative sum)**. Ví dụ `[0.6, 0.3, 0.1]` thành `[0.6, 0.9, 1.0]`.
- `enumerate(cum, 1)` đánh số bắt đầu từ 1 thay vì 0.
- `"#" * int(c * 40)` vẽ thanh ngang dài tối đa 40 ký tự, giống biểu đồ ở Bài 6.
- `cum >= 0.95` cho ra mảng `True`/`False`. `np.argmax` tìm vị trí `True` **đầu tiên**. Cộng 1 vì chỉ số bắt đầu từ 0.

**Kết quả mong đợi** (mình đã chạy thử với `pca.py` của bạn):
```
k= 1  tich luy = 0.6426  #########################
k= 2  tich luy = 0.9245  ####################################
k= 3  tich luy = 0.9980  #######################################
k= 4  tich luy = 0.9984  #######################################
...
k=10  tich luy = 1.0000  ########################################
So chieu can de giu 95%: 3
k=1: loi tai tao (MSE) = 1.1964
k=2: loi tai tao (MSE) = 0.2528
k=3: loi tai tao (MSE) = 0.0066
k=5: loi tai tao (MSE) = 0.0043
```

**Đọc kết quả:**
- Từ k=3 trở đi, đường tích lũy gần như **nằm ngang**. Điểm gãy đó gọi là **"khuỷu tay" (elbow)**. PCA đã tìm đúng 3 nguồn thật.
- Lỗi tái tạo giảm mạnh tới k=3 (0.0066). Từ k=3 lên k=5 chỉ giảm thêm rất ít (còn 0.0043). Phần lỗi còn lại đó chỉ là nhiễu.
- Bạn nén được 10 cột xuống 3 cột mà gần như không mất thông tin.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 chon_k.py`, rồi nhắn "xong".

Mình chưa làm: chưa commit file vừa chuyển; mình sẽ commit cùng với bài này.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> __pycache__
> chon_k.py
> pca.py
> k= 1 tich luy = 0.6426#########################
> k= 2 tich luy = 0.9245####################################
> k= 3 tich luy = 0.9980#######################################
> k= 4 tich luy = 0.9984#######################################
> k= 5 tich luy = 0.9987#######################################
> k= 6 tich luy = 0.9990#######################################
> k= 7 tich luy = 0.9993#######################################
> k= 8 tich luy = 0.9996################################… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> 0 # Dimensionality Reduction
> 9 ## Learning Objectives
> 16 ## The Problem
> 24 ## The Concept
> 26 ### The curse of dimensionality
> 44 ### PCA: find the directions that matter
> 69 ### Explained variance ratio
> 84 ### Choosing the number of components
> 92 ### t-SNE: preserve neighborhoods
> 105 ### UMAP: faster, better global structure
> 117 ### When to use which
> 130 ### Kernel PCA
> 162 ### Reconstruction Error
> 198 ## Build It
> 207 ### Step 1: PCA from scratch
> 248 ### Step 2: Test on synthetic data
> 270 ### Step … [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 1
> ### t-SNE: preserve neighborhoods
> 
> t-Distributed Stochastic Neighbor Embedding (t-SNE) is designed for visualization. It maps high-dimensional data to 2D (or 3D) while preserving which points are near each other.
> 
> The intuition: in the original space, compute a probability distribution over pairs of points based on their distances. Near points get high probability. Far points get low probability. Then find a 2D arrangement where the same probability distribution holds. Points that we… [đã cắt]

## Gia sư

`chon_k.py` chạy đúng: k=3 giữ 99.80%, và lỗi tái tạo khớp bảng. Bạn thử thêm k=4 (lỗi 0.0054), và con số đó cũng nằm đúng chỗ giữa k=3 và k=5. **Phần 3 trên 5 xong.**

---

**Phần 4 trên 5: Khi PCA không đủ: t-SNE, UMAP, kernel PCA.** Phần này chỉ có lý thuyết, không có code.

**Hạn chế của PCA:** PCA chỉ **xoay hệ trục rồi bỏ bớt trục**. Đây là phép biến đổi **tuyến tính** (Bài 3). Nếu dữ liệu nằm trên một mặt **cong**, PCA sẽ ép dẹt nó và làm hỏng cấu trúc.

**Ví dụ đời thường:** một tờ giấy bị cuộn tròn lại như cuộn chả giò.
- **PCA** nhìn từ trên xuống và chụp ảnh. Các lớp giấy chồng lên nhau, nên những điểm vốn ở xa nhau trên tờ giấy lại trông như sát nhau.
- **t-SNE và UMAP** **trải phẳng** tờ giấy ra. Điểm nào vốn kề nhau trên tờ giấy thì vẫn kề nhau.

**1. t-SNE (t-Distributed Stochastic Neighbor Embedding):**
- Trong không gian gốc, tính "xác suất hai điểm là hàng xóm": gần nhau thì xác suất cao, xa nhau thì thấp (Bài 6).
- Sau đó tìm một cách xếp các điểm trong 2D sao cho các xác suất đó giống nhất có thể. Mức "giống" được đo bằng **KL divergence**, đúng thứ bạn học ở Bài 9.
- Tham số **perplexity** (5–50) quy định mỗi điểm quan tâm tới khoảng bao nhiêu hàng xóm. Đây cũng là perplexity của Bài 9.
- **Lưu ý quan trọng:** **khoảng cách giữa các cụm trên hình t-SNE không có ý nghĩa**. Chỉ có việc các điểm tạo thành cụm là có ý nghĩa.
- Mỗi lần chạy ra một hình khác, và chạy chậm khi có hơn khoảng 10.000 điểm.

**2. UMAP (Uniform Manifold Approximation and Projection):** cùng ý tưởng với t-SNE, nhưng:
- **nhanh hơn**, chạy được hàng triệu điểm;
- **vị trí tương đối giữa các cụm có ý nghĩa hơn** so với t-SNE.

**3. Kernel PCA:**
- Ví dụ kinh điển: hai vòng tròn lồng nhau. Không có đường thẳng nào tách được hai vòng.
- Kernel PCA "nhấc" dữ liệu lên một không gian nhiều chiều hơn, nơi hai vòng tách rời nhau, rồi mới làm PCA ở đó. Cách làm này gọi là **kernel trick**, và mô hình SVM cũng dùng nó.
- Nhược điểm: phải tạo một ma trận n×n, nên **tốn bộ nhớ** khi có nhiều điểm.

**Khi nào dùng cái nào:**

| Mục đích | Dùng |
|---|---|
| Tiền xử lý trước khi huấn luyện, nén dữ liệu | **PCA** (nhanh, chính xác, có thể đảo ngược) |
| Vẽ dữ liệu lên 2D để nhìn các cụm | **t-SNE** (dữ liệu nhỏ) hoặc **UMAP** (dữ liệu lớn) |
| Dữ liệu cong, số mẫu ít | **Kernel PCA** |

**Phần 4 trên 5 xong.**

---

**Phần 5 cần bạn quyết định.** Phần cuối của bài gốc dùng thư viện **scikit-learn**, máy bạn chưa có:
- tải bộ ảnh chữ số viết tay **MNIST** (khoảng 15 MB mỗi lần chạy lần đầu, cần mạng);
- so PCA tự viết với PCA của scikit-learn;
- chạy t-SNE trên 5.000 ảnh (khoảng 30 giây);
- dùng PCA làm bước tiền xử lý cho một bộ phân loại, rồi xem độ chính xác thay đổi thế nào theo k.

Cài scikit-learn bằng `pip install scikit-learn` vào `.venv`, mất khoảng 30 MB và dưới 1 phút. Bạn sẽ còn dùng thư viện này ở các phase sau.

**Việc tiếp theo, dưới 2 phút:** chọn một trong hai:
- **(a)** cài scikit-learn và làm Phần 5;
- **(b)** bỏ qua Phần 5, mình ghi chép rồi đóng Bài 10.

Mình chưa làm: chưa đo chính xác dung lượng scikit-learn và MNIST; các con số ở trên là ước lượng.

## Người học

a

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 1
> ~/Documents/AI/ai-learning/.venv/bin/python3
> ~/.local/bin/pip
> ~/Documents/AI/ai-learning/.venv/bin/python3: No module named pip
> Traceback (most recent call last):
>   File "<string>", line 1, in <module>
>     import sklearn; print(sklearn.__version__)
>     ^^^^^^^^^^^^^^
> ModuleNotFoundError: No module named 'sklearn'

## Gia sư

*[công cụ: Bash]*

## Người học

> ~/.local/bin/uv
> home = ~/.local/share/uv/python/cpython-3.13-linux-x86_64-gnu/bin
> implementation = CPython
> uv = 0.13.7
> version_info = 3.13
> include-system-site-packages = false
> prompt = ai-learning
> .venv
> venv-ignored

## Gia sư

*[công cụ: Bash]*

## Người học

>  + narwhals==2.31.0
>  + scikit-learn==1.9.1
>  + scipy==1.18.1
>  + threadpoolctl==3.8.0
> 1.9.1

## Gia sư

*[công cụ: Bash]*

## Người học

> ImportError: `fetch_openml` requires pandas.
> 
> The above exception was the direct cause of the following exception:
> 
> Traceback (most recent call last):
>   File "~/.claude-tmp/claude-1000/s/732689411374/scratchpad/mn.py", line 9, in <module>
>     mnist = fetch_openml("mnist_784", version=1, as_frame=False, parser="auto")
>   File "~/Documents/AI/ai-learning/.venv/lib/python3.13/site-packages/sklearn/utils/_param_validation.py", line 218, in wrapper
>     return func(*args, **kwargs)
>   File "~/Documents/… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> X: (5000, 784), y: (5000,), tai mat 44.8s
> 50 chieu giu 82.91% phuong sai
> 2 chieu giu  17.27% phuong sai
> Ty le cua ban:   [0.09867566 0.07404546]
> Ty le sklearn:   [0.09867566 0.07404546]
> Chenh lech lon nhat: 0.0351626699
> t-SNE: (5000, 2), mat 8.3s
> 15M	~/scikit_learn_data

## Gia sư

Đã cài xong scikit-learn và tải MNIST về (15 MB). Mình đang chạy thử phần code tiếp theo trước khi gửi cho bạn.

## Gia sư

*[công cụ: Bash]*

## Người học

> Ty le cua ban:   [0.09867566 0.07404546]
> Ty le sklearn:   [0.09867566 0.07404546]
> Chenh lech lon nhat: 0.0700249446
> t-SNE: (5000, 2), mat 8.0s
> Do lon gia tri X2: toi da 2093.1
> PCA 2D: doan dung chu so nho hang xom = 43.90%
> t-SNE 2D: doan dung chu so nho hang xom = 92.94%
> k= 10  accuracy=0.8160  variance=0.4939
> k= 30  accuracy=0.8920  variance=0.7361
> k= 50  accuracy=0.8990  variance=0.8291
> k=100  accuracy=0.8430  variance=0.9182
> k=200  accuracy=0.8680  variance=0.9689
> tong 116s

## Gia sư

*[công cụ: Bash]*

## Người học

>       1 Chenh lech lon nhat: 0.0000000000
>       4 ~/Documents/AI/ai-learning/.venv/lib/python3.13/site-packages/sklearn/linear_model/_logistic.py:599: ConvergenceWarning: lbfgs failed to converge after 1000 iteration(s) (status=1):

## Gia sư

scikit-learn 1.9.1 đã được cài vào `.venv` (bằng `uv`, vì `.venv` của bạn không có `pip`). MNIST đã tải về máy, nên những lần chạy sau sẽ không cần tải lại.

---

**Phần 5 trên 5: PCA trên ảnh chữ số thật (MNIST).** Phần này có 2 bước.

**MNIST là gì:** 70.000 ảnh chữ số viết tay từ 0 đến 9. Mỗi ảnh là một lưới 28×28 = **784 điểm ảnh (pixel)**, nên mỗi ảnh là **một điểm trong không gian 784 chiều**. Đây đúng là tình huống bị "lời nguyền số chiều" ở Phần 1.

**Bước 1 trên 2:** tạo file `code/mnist_pca.py` (cùng thư mục với `pca.py`):

```python
import time
import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.decomposition import PCA as SklearnPCA
from sklearn.manifold import TSNE
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import cross_val_score
from pca import PCA

mnist = fetch_openml("mnist_784", version=1, as_frame=False, parser="liac-arff")
X = mnist.data[:5000].astype(float)
y = mnist.target[:5000].astype(int)
print(f"X: {X.shape}, y: {y.shape}")

pca50 = PCA(n_components=50).fit(X)
print(f"50 chieu giu {sum(pca50.explained_variance_ratio_):.2%} phuong sai")

pca2 = PCA(n_components=2)
X2 = pca2.fit_transform(X)
print(f"2 chieu giu  {sum(pca2.explained_variance_ratio_):.2%} phuong sai")

sk = SklearnPCA(n_components=2, svd_solver="full")
X2_sk = sk.fit_transform(X)
print(f"Ty le cua ban:   {pca2.explained_variance_ratio_}")
print(f"Ty le sklearn:   {sk.explained_variance_ratio_}")
diff = np.abs(np.abs(X2) - np.abs(X2_sk))
print(f"Chenh lech lon nhat: {diff.max():.10f}")

t0 = time.time()
X_tsne = TSNE(n_components=2, perplexity=30, random_state=42).fit_transform(X)
print(f"t-SNE: {X_tsne.shape}, mat {time.time() - t0:.1f}s")

for ten, Z in [("PCA 2D", X2), ("t-SNE 2D", X_tsne)]:
    acc = cross_val_score(KNeighborsClassifier(5), Z, y, cv=5).mean()
    print(f"{ten}: doan dung chu so nho hang xom = {acc:.2%}")
```

**Giải thích:**
- `fetch_openml(...)` tải MNIST từ trang OpenML, rồi lưu vào thư mục `~/scikit_learn_data`.
  - `as_frame=False` trả về mảng NumPy thay vì bảng pandas.
  - `parser="liac-arff"` đọc file mà không cần cài thêm pandas. Bài gốc dùng `"auto"`, nhưng lựa chọn đó cần pandas.
- `[:5000]` chỉ lấy 5.000 ảnh đầu cho nhanh. `y` là nhãn, tức chữ số đúng của mỗi ảnh.
- `PCA as SklearnPCA`: đặt tên khác cho PCA của scikit-learn, để không trùng với lớp `PCA` bạn tự viết.
- `svd_solver="full"`: yêu cầu scikit-learn tính **chính xác**. Nếu không có tham số này, nó dùng một cách tính xấp xỉ ngẫu nhiên, và kết quả lệch một chút mỗi lần chạy.
- `np.abs(np.abs(X2) - np.abs(X2_sk))`: lấy trị tuyệt đối **trước** khi so. Lý do: nếu `v` là vector riêng thì `-v` cũng là vector riêng (Bài 3), nên hai thư viện có thể cho kết quả **ngược dấu** mà vẫn đều đúng.
- **Phép đo cuối cùng: bản đồ 2D tốt tới đâu?**
  - `KNeighborsClassifier(5)`: đoán chữ số của một điểm bằng cách hỏi **5 hàng xóm gần nhất** trên bản đồ 2D. Nếu các chữ số giống nhau tụ thành cụm thì cách đoán này sẽ đúng nhiều.
  - `cross_val_score(..., cv=5)`: chia dữ liệu làm 5 phần, lần lượt dùng mỗi phần để kiểm tra, rồi lấy trung bình độ chính xác.

**Kết quả mong đợi** (mình đã chạy thử với `pca.py` của bạn):
```
X: (5000, 784), y: (5000,)
50 chieu giu 82.91% phuong sai
2 chieu giu  17.27% phuong sai
Ty le cua ban:   [0.09867566 0.07404546]
Ty le sklearn:   [0.09867566 0.07404546]
Chenh lech lon nhat: 0.0000000000
t-SNE: (5000, 2), mat 8.0s
PCA 2D: doan dung chu so nho hang xom = 43.90%
t-SNE 2D: doan dung chu so nho hang xom = 92.94%
```
Lần chạy đầu mất khoảng **45 giây** để tải MNIST. Thời gian t-SNE có thể khác một chút tùy máy.

**Đọc kết quả:**
- **PCA bạn tự viết khớp scikit-learn hoàn toàn**, chênh lệch bằng 0.
- 784 chiều nén xuống **50 chiều vẫn giữ 83%** phương sai. Nhưng nén xuống 2 chiều thì chỉ giữ được 17%.
- Trên bản đồ 2D, **t-SNE cho kết quả 93%**, còn **PCA chỉ 44%**. t-SNE gom các chữ số thành cụm rõ ràng, còn PCA chồng chúng lên nhau. Đó là lý do có câu "dùng t-SNE để **vẽ**, dùng PCA để **nén**".

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 mnist_pca.py`, rồi nhắn "xong".

Mình chưa làm: chưa cài pandas và umap-learn; Bước 5 (UMAP) của bài gốc mình bỏ qua. MNIST được lưu ở `~/scikit_learn_data`, nằm ngoài repo, nên sẽ không bị commit.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> __pycache__
> chon_k.py
> mnist_pca.py
> pca.py
> X: (5000, 784), y: (5000,)
> 50 chieu giu 82.91% phuong sai
> 2 chieu giu 17.27% phuong sai
> Ti le cua ban: [0.09867566 0.07404546]
> Ty le sklearn: [0.09867566 0.07404546]
> Chenh lech lon nhat: 0.0000000000
> t-SNE: (5000, 2), mat 6.9s
> PCA 2D: doan dung chu so nho hang xom = 43.90%
> t-SNE 2D: doan dung chu so nho hang xom = 92.94%

## Gia sư

Mọi số đều khớp. PCA của bạn trùng với scikit-learn (chênh lệch bằng 0), và trên bản đồ 2D t-SNE đúng 93% còn PCA đúng 44%. **Phần 5: xong Bước 1 trên 2.**

---

**Bước 2 trên 2: dùng PCA làm bước tiền xử lý cho một bộ phân loại**

**Ví dụ đời thường:** bạn tóm tắt một cuốn sách 784 trang thành k trang rồi đưa cho người khác đọc để làm bài kiểm tra.
- Tóm tắt quá ngắn thì thiếu ý.
- Tóm tắt quá dài thì người đọc bị ngợp bởi chi tiết vụn vặt.

Có một độ dài "vừa đủ" cho kết quả tốt nhất.

Tạo file `code/pca_classifier.py`:

```python
from sklearn.datasets import fetch_openml
from sklearn.decomposition import PCA as SklearnPCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

mnist = fetch_openml("mnist_784", version=1, as_frame=False, parser="liac-arff")
X = mnist.data[:5000].astype(float)
y = mnist.target[:5000].astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

for k in [10, 30, 50, 100, 200]:
    pca_k = SklearnPCA(n_components=k)
    X_tr = pca_k.fit_transform(X_train)
    X_te = pca_k.transform(X_test)

    clf = LogisticRegression(max_iter=1000, random_state=42)
    clf.fit(X_tr, y_train)
    acc = accuracy_score(y_test, clf.predict(X_te))
    var_captured = sum(pca_k.explained_variance_ratio_)
    print(f"k={k:>3d}  accuracy={acc:.4f}  variance={var_captured:.4f}")
```

**Giải thích:**
- `train_test_split(..., test_size=0.2)` chia dữ liệu: 80% (4.000 ảnh) để **học**, 20% (1.000 ảnh) để **kiểm tra**. Mô hình không được nhìn thấy phần kiểm tra lúc học.
- `fit_transform(X_train)` **học** các hướng chính **chỉ từ dữ liệu huấn luyện**. `transform(X_test)` dùng lại đúng các hướng đó cho dữ liệu kiểm tra.
  - Nếu gọi `fit` trên cả tập kiểm tra, thông tin của bài thi sẽ lọt vào lúc học. Lỗi này gọi là **rò rỉ dữ liệu (data leakage)**.
- `LogisticRegression` là bộ phân loại đơn giản: một lớp mạng tuyến tính, rồi softmax (Bài 6), rồi loss cross-entropy (Bài 9).
- `clf.fit` là huấn luyện, `clf.predict` là dự đoán. `accuracy_score` là tỉ lệ đoán đúng.
- `{k:>3d}` in số nguyên căn phải, rộng 3 ký tự, để các cột thẳng hàng.

**Kết quả mong đợi** (mình đã chạy thử, mất khoảng 1 phút):
```
k= 10  accuracy=0.8160  variance=0.4939
k= 30  accuracy=0.8920  variance=0.7361
k= 50  accuracy=0.8990  variance=0.8291
k=100  accuracy=0.8430  variance=0.9182
k=200  accuracy=0.8680  variance=0.9689
```
Bạn sẽ thấy vài dòng **`ConvergenceWarning`**. Đây là cảnh báo, không phải lỗi: thuật toán tối ưu (Bài 8) chạy hết 1000 vòng mà loss vẫn chưa dừng hẳn. Kết quả vẫn dùng được.

**Đọc kết quả:**
- Độ chính xác **tăng tới k=50** (89.9%), rồi **giảm** ở k=100 và k=200.
- **Nhiều chiều hơn không có nghĩa là tốt hơn.** Với chỉ 4.000 ảnh để học, các chiều phía sau chủ yếu là nhiễu, và mô hình học thuộc cả nhiễu. Hiện tượng này gọi là **quá khớp (overfitting)**.
- k ≈ 50 là điểm vận hành hợp lý: chỉ dùng 50 trên 784 chiều (khoảng 6%) mà cho độ chính xác cao nhất.

**Việc tiếp theo, dưới 2 phút:** gõ, lưu, chạy `python3 pca_classifier.py`, rồi nhắn "xong".

Mình chưa kiểm tra: kết quả của `LogisticRegression` có thể lệch ở chữ số cuối nếu máy bạn dùng phiên bản BLAS khác.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> Exit code 1
> __pycache__
> chon_k.py
> mnist_pca.py
> pca.py
> pca_classifier.py

## Gia sư

*[công cụ: Bash]*

## Người học

>         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
>     )
>     ^
>   File "~/Documents/AI/ai-learning/.venv/lib/python3.13/site-packages/sklearn/utils/validation.py", line 3058, in validate_data
>     X, y = check_X_y(X, y, **check_params)
>            ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
>   File "~/Documents/AI/ai-learning/.venv/lib/python3.13/site-packages/sklearn/utils/validation.py", line 1347, in check_X_y
>     y = _check_y(y, multi_output=multi_output, y_numeric=y_numeric, estimator=… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> 8:X = mnist.data[:5000].astype(float)
> 9:y = mnist.data[:5000].astype(int)
> 10:X_train, X_test, y_train, y_test = train_test_split(
> 15:    X_tr = pca_k.fit_transform(X_train)
> 19:    clf.fit(X_tr, y_train)

## Gia sư

Chương trình dừng với lỗi `ValueError: y should be a 1d array, got an array of shape (4000, 784)`.

**Vị trí lỗi:** dòng 9 trong `pca_classifier.py`:
```python
y = mnist.data[:5000].astype(int)
```

**Nguyên nhân:** dòng này lấy `mnist.data` (các điểm ảnh) thay vì `mnist.target` (nhãn). Vì vậy `y` thành một bảng 784 cột chứ không phải danh sách chữ số. Đây lại là lỗi chép nhầm dòng liền kề: dòng 8 phía trên dùng `.data`.

**Cách sửa:**
```python
y = mnist.target[:5000].astype(int)
```

**Việc tiếp theo, dưới 2 phút:** sửa, lưu, chạy lại. Dòng đầu kết quả đúng là `k= 10  accuracy=0.8160  variance=0.4939`.

## Người học

xong

## Gia sư

*[công cụ: Bash]*

## Người học

> k= 10 accuracy=0.8100 variance=0.4939
> k= 30 accuracy=0.8930 variance=0.7361
> k= 50 accuracy=0.8990 variance=0.8291
> k=100 accuracy=0.8580 variance=0.9181
> k=200 accuracy=0.8680 variance=0.9689

## Gia sư

Chương trình chạy đúng. Vẫn đỉnh ở **k=50 với 89.9%**, rồi giảm khi k lớn hơn.

Một vài số lệch nhẹ so với mình, ví dụ k=10 ra 0.8100 thay vì 0.8160. Đây **không phải lỗi của bạn**. `SklearnPCA` ở bài này không có `svd_solver="full"` hay `random_state`, nên nó dùng cách tính xấp xỉ ngẫu nhiên và mỗi lần chạy lệch một chút. Hình dạng tổng thể (tăng rồi giảm) vẫn giữ nguyên.

**Phần 5 trên 5 xong. Lý thuyết và code của Bài 10 đã xong, đồng thời khép lại phần toán nền của Phase 1.**

**Bài tập của bài gốc:**
1. Viết hàm `inverse_transform`, rồi vẽ lỗi tái tạo theo k. Bạn đã làm phần lớn việc này trong `chon_k.py`.
2. Chạy t-SNE với perplexity 5, 30 và 100, rồi so các cụm.
3. Dùng `make_classification` tạo dữ liệu có 5 đặc trưng thật, rồi xem PCA có tìm ra con số 5 không.

**Việc tiếp theo, dưới 2 phút:** chọn một trong hai:
- **(a)** xem lời giải bài tập;
- **(b)** bỏ qua bài tập, mình ghi chép rồi đóng Bài 10.

## Người học

b

## Gia sư

*[công cụ: Bash]*

## Người học

> # Bài giảng: 01-math-foundations/10-dimensionality-reduction
> 
> Bài gốc: upstream/phases/01-math-foundations/10-dimensionality-reduction/
> # Ghi chú: 01-math-foundations/10-dimensionality-reduction
> 
> Bài gốc: upstream/phases/01-math-foundations/10-dimensionality-reduction/
> # Ôn tập: 01-math-foundations/10-dimensionality-reduction
> 
> Bài gốc: upstream/phases/01-math-foundations/10-dimensionality-reduction/
> # Nhật ký chat: 01-math-foundations/10-dimensionality-reduction
> 
> Bài gốc: upstream/phases/01-math… [đã cắt]

## Gia sư

*[công cụ: Bash]*

## Người học

> # Phase 1, Bài 9: Lý thuyết thông tin (Information Theory)
> 
> Bài gốc: upstream/phases/01-math-foundations/09-information-theory/ · Loại: Learn · ~60 phút
> 
> ## Mục tiêu
> - Entropy, cross-entropy, KL divergence và quan hệ giữa chúng.
> - Giảm cross-entropy = tăng log-likelihood (MLE).
> - Mutual information để xếp hạng đặc trưng.
> - Perplexity = số lựa chọn hiệu dụng của mô hình.
> 
> ## Lý thuyết
> - Độ bất ngờ I(x) = −log₂ p(x) (bit; log tự nhiên → nat). Chắc chắn: 0; đồng xu: 1; xúc xắc ra 6: 2.58; 1/1000: 9… [đã cắt]
