# Hình tương tác cho bài giảng Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Gia sư Gemini trong DeepTutor vẽ hình tương tác bằng công cụ `visualize` có sẵn (B), và Claude dùng Archify làm sơ đồ luồng / trang giải thích khi người học gọi (A).

**Architecture:** B chỉ thêm một dòng vào `RULES` trong `scripts/deeptutor_sync.py`; timer mỗi phút tự ghi lại journal khi `RULES` đổi (`ensure_journal`). A là skill Archify cài riêng cho repo này (thư mục skill bị gitignore), kết quả lưu ở `lessons/<id>/hinh/*.html`.

**Tech Stack:** Python 3 + pytest (tests hiện có), DeepTutor 1.7.5 trong Docker, systemd user timer, Archify 3.3.5 (`npx skills`).

**Spec:** `docs/superpowers/specs/2026-12-11-interactive-visuals-design.md`

## Global Constraints

- Repo công khai: không commit key, email, đường dẫn cá nhân (`/home/<user>`), kể cả bên trong file HTML.
- Không sửa `upstream/`. Không đổi quy trình "xong bài".
- Không chạy `npx` trước khi người học xác nhận phạm vi cài.
- OpenUI: không dùng. Không viết gói visualizer riêng cho DeepTutor.
- Archify chỉ chạy khi người học gọi; `CLAUDE.md` có `[archify explainer: on-demand]`.
- Loại hình B: `geogebra`/`html` (tham số kéo được), `chartjs` (số liệu), `mermaid` (luồng).

## Review Focus

- File HTML trong `lessons/<id>/` chứa `/home/...`: `commit_push` từ chối, `xong bài` kẹt ở `pending` và thử lại mỗi phút. Grep trước khi lưu (Task 4).
- Hình do Gemini hoặc Archify vẽ sai kiến thức: đối chiếu với code đã chạy của bài.
- `RULES` phình ra: nó được chèn vào mọi chat, tốn token Gemini. Test giới hạn số dòng (Task 1).
- Cài Archify cho repo mà quên gitignore: `git add -A` đẩy cả skill lên repo công khai. Kiểm tra `git status` sau khi cài (Task 3).
- Thư mục skill `archify` đã có file lạ: dừng, không ghi đè.

---

### Task 0: Chuẩn bị DeepTutor trên máy này

**Files:** không sửa repo. Tạo `~/.config/systemd/user/ai-learning-sync.service` và `ai-learning-sync.timer`.

- [ ] **Step 1: Người học nhập key Gemini**

Mở http://127.0.0.1:3782 → Settings → Providers: thêm key, chat model `gemini-3.5-flash-lite`, embedding `gemini-embedding-2` (theo `deeptutor/README.md`).
Run: `cd deeptutor && docker compose exec deeptutor python -m deeptutor_cli doctor --online`
Expected: doctor không báo lỗi provider.

- [ ] **Step 2: Tạo KB `ai-learning`**

Xem cú pháp: `docker compose exec -T deeptutor python -m deeptutor_cli kb create --help`. Tạo KB `ai-learning` từ `/app/curriculum/upstream/phases/01-math-foundations`, các `bai-giang.md`/`ghi-chu.md`/`on-tap.md` trong `/app/curriculum/lessons/01-math-foundations/*/`, và `/app/curriculum/PROGRESS.md`; đặt làm mặc định (`kb set-default`).
Expected: `kb list` có `ai-learning`.

- [ ] **Step 3: Tạo timer**

Service `Type=oneshot`, `WorkingDirectory=<repo>`, `ExecStart=/usr/bin/python3 scripts/deeptutor_sync.py`. Timer `OnCalendar=minutely`. Chạy `systemctl --user daemon-reload && systemctl --user enable --now ai-learning-sync.timer` và `loginctl enable-linger`.
Expected: `journalctl --user -u ai-learning-sync -n 5` có dòng `journal updated` hoặc `idle`.

### Task 1: Thêm luật vẽ hình vào RULES

**Files:**
- Modify: `scripts/deeptutor_sync.py` (hằng `RULES`, dòng 31–36)
- Test: `tests/test_deeptutor_sync.py`

**Interfaces:**
- Produces: `RULES` có thêm một dòng về hình; `ensure_journal` tự ghi lại journal ở lần timer kế tiếp (không cần code mới).

- [ ] **Step 1: Viết test fail**

Trong `class SyncTests` thêm `test_rules_ask_for_visuals`: với mỗi tên trong `("visualize", "geogebra", "chartjs", "mermaid")` assert có trong `s.RULES`; assert `len(s.RULES.splitlines()) <= 8`.

- [ ] **Step 2: Chạy, thấy fail**

Run: `python3 -m pytest tests/test_deeptutor_sync.py::SyncTests::test_rules_ask_for_visuals -q`
Expected: FAIL (assertion)

- [ ] **Step 3: Sửa `RULES`**

Thêm một dòng: khi khái niệm có tham số kéo được (rank k, góc xoay, learning rate) dùng công cụ visualize loại geogebra hoặc html có thanh trượt; số liệu dùng chartjs; luồng/các bước (shape tensor qua attention) dùng mermaid; mỗi hình kèm một câu nói hình cho thấy gì; không vẽ khi không cần.

- [ ] **Step 4: Chạy toàn bộ tests**

Run: `python3 -m pytest tests -q`
Expected: tất cả PASS.

- [ ] **Step 5: Commit** (chỉ khi người học cho commit)

```bash
git add scripts/deeptutor_sync.py tests/test_deeptutor_sync.py
git commit -m "feat: gia sư DeepTutor vẽ hình bằng visualize khi khái niệm cần"
```

### Task 2: Chạy thử B trên bài 12 (go / no-go)

**Files:** không sửa file (trừ ghi kết quả vào spec nếu no-go).

- [ ] **Step 1: Kiểm tra journal đã có luật mới**

Run: `grep -c geogebra deeptutor/data/learning_journal/journal.json`
Expected: ≥ 1 (sau tối đa 1 phút kể từ Task 1).

- [ ] **Step 2: Chat thử**

Trong http://127.0.0.1:3782 mở "New conversation", chọn KB `ai-learning`, gõ "Dạy bài 12 phần 1 (shape và strides của Tensor)". Nếu chat không tự gọi visualize, tìm chỗ bật trong UI và ghi lại vào spec mục "Để người làm quyết".
Expected: ít nhất một hình tương tác hiện trong chat.

- [ ] **Step 3: Chấm cùng người học**

Hình hiện, đúng kiến thức, dùng được → **go**. Không hiện / hỏng / sai nhiều → **no-go**: ghi vào spec, `git revert` commit Task 1, chỉ dùng A.

### Task 3: Cài Archify cho repo này

**Files:**
- Modify: `.gitignore` (thêm thư mục skill installer báo, ví dụ `.agents/` hoặc `.claude/skills/`)
- Modify: `CLAUDE.md` (thêm dòng `[archify explainer: on-demand]` và một dòng trong "Cách dạy": khi người học gọi "vẽ hình", dùng Archify, lưu `lessons/<id>/hinh/`)

- [ ] **Step 1: Xác nhận với người học**

Báo: lệnh `npx` sẽ tải code từ archify.si, cài chỉ cho repo này. Chờ đồng ý.

- [ ] **Step 2: Liệt kê, chưa cài**

Run: `npx -y skills@latest add https://archify.si --list --full-depth`
Expected: đúng hai skill `archify` và `archify-pr`. Khác thì dừng.

- [ ] **Step 3: Cài**

Nếu thư mục đích đã có `archify` với file lạ: dừng và báo. Run: `npx -y skills@latest add https://archify.si --skill archify --skill archify-pr --agent claude-code --copy --yes`

- [ ] **Step 4: Kiểm tra**

Run: `node <thư-mục-đã-cài>/archify/bin/archify.mjs doctor`
Expected: doctor báo ổn.

- [ ] **Step 5: Gitignore + CLAUDE.md**

Thêm thư mục skill vào `.gitignore`, thêm hai dòng vào `CLAUDE.md`.
Run: `git status --short`
Expected: chỉ thấy `.gitignore` và `CLAUDE.md` đổi, không thấy file skill.

- [ ] **Step 6: Commit** (chỉ khi người học cho commit), rồi khởi động lại Claude Code để nạp skill

```bash
git add .gitignore CLAUDE.md
git commit -m "chore: Archify cho repo, chỉ chạy khi gọi"
```

### Task 4: Trang giải thích SVD bằng Archify (bài 11)

**Files:**
- Create: `lessons/01-math-foundations/11-singular-value-decomposition/hinh/svd-giai-thich.html`
- Modify: `lessons/01-math-foundations/11-singular-value-decomposition/bai-giang.md` (một dòng link tương đối)

**Interfaces:**
- Consumes: skill `archify` (Task 3).

- [ ] **Step 1: Tạo trang vào thư mục tạm**

Người học gọi: "Dùng Archify làm trang giải thích SVD bằng tiếng Việt: A = UΣVᵀ, ý nghĩa từng ma trận, nén ảnh bằng rank k, khử nhiễu bằng lstsq", nguồn là `bai-giang.md` và `code/` của bài 11. Lưu ra scratchpad, chưa vào `lessons/`.

- [ ] **Step 2: Rà dữ liệu riêng**

Run: `grep -nE "/home/|@[a-z0-9.-]+\.[a-z]{2,}|api[_-]?key" <file-tạm>`
Expected: không có dòng nào. Có thì sửa trước khi đi tiếp.

- [ ] **Step 3: Đối chiếu kiến thức**

Mở bằng trình duyệt; so công thức và số trong trang với kết quả chạy `svd_numpy.py`, `nen_anh.py`, `khu_nhieu.py` (ví dụ nghiệm `[1.5, 1.6667]`). Sai thì sửa hoặc bỏ.

- [ ] **Step 4: Lưu và link**

Chép vào `hinh/svd-giai-thich.html`, thêm link từ `bai-giang.md`.

- [ ] **Step 5: Commit** (chỉ khi người học cho commit)

```bash
git add lessons/01-math-foundations/11-singular-value-decomposition
git diff --cached --stat
git commit -m "feat: trang giải thích SVD bằng Archify"
```
