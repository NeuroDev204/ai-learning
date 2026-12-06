# AI Learning Repo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a public GitHub repo `ai-learning` that lets the learner study all lessons of `ai-engineering-from-scratch` in Vietnamese, in order, with progress and chat history synced across machines.

**Architecture:** Plain git repo. Upstream curriculum is a pinned submodule. Small Python scripts (stdlib only) generate `PROGRESS.md`, scaffold a lesson folder, and export redacted chat logs. `CLAUDE.md` holds the teaching rules so any machine resumes the same way. DeepTutor runs from a pinned Docker image, keys in a gitignored `.env`.

**Tech Stack:** git, GitHub CLI (`gh`), Python 3.11+ stdlib, pytest, bash, Docker.

**Spec:** `docs/superpowers/specs/2026-12-06-ai-learning-repo-design.md`

## Global Constraints

- Repo: public, name `ai-learning`, under the user's existing GitHub account (`gh auth status` decides).
- Upstream: `https://github.com/rohitg00/ai-engineering-from-scratch` as submodule at `upstream/`, pinned to one commit.
- Lesson folders: `lessons/<phase-slug>/<lesson-slug>/` using upstream's own slugs (ASCII), e.g. `lessons/00-setup-and-tooling/01-dev-environment/`.
- Each lesson folder holds exactly: `bai-giang.md`, `ghi-chu.md`, `on-tap.md`, `nhat-ky-chat.md`, `code/`.
- Lesson id = `<phase-slug>/<lesson-slug>` (lesson numbers repeat across phases, so never use the number alone).
- Order of lessons = sorted directory names under `upstream/phases/*/*/`, directories only (skip `README.md`).
- Teaching language Vietnamese; technical terms stay English with an explanation.
- No API key, `.env`, email, or personal data in git. Repo is public.
- Scripts: stdlib only, tests with pytest in `tests/`.

## Review Focus

- Same lesson number in two phases (`01` exists in every phase): ids must stay unique; test in Task 2.
- Upstream updated and a new lesson appears mid-list: regenerating must keep existing checkmarks; test in Task 2.
- Phase folder containing `README.md` or other non-lesson files: must not become lessons; test in Task 2.
- Chat log contains `sk-ant-...`, `AIza...`, `ghp_...` keys or an email address: must be replaced with `[REDACTED]`; test in Task 4.
- Transcript with huge tool outputs or non-text blocks: export must not crash and must truncate; test in Task 4.
- Fresh machine where submodule is not initialized: `setup.sh` must init it and fail loudly if it cannot; verified in Task 6.

---

### Task 1: Repo skeleton, submodule, GitHub remote

**Files:**
- Create: `ai-learning/` (new repo root; move `docs/` from `docs` into it)
- Create: `.gitignore`, `README.md`, `lessons/.gitkeep`

**Interfaces:**
- Produces: repo root path `ai-learning/`, `upstream/` submodule, `origin` remote on GitHub.

- [ ] **Step 1:** `git init` in `ai-learning/`, default branch `main`; move the spec and this plan into `ai-learning/docs/superpowers/{specs,plans}/`.
- [ ] **Step 2:** `.gitignore` must ignore `.env`, `deeptutor/data/`, `.venv/`, `__pycache__/`, `*.pyc`.
- [ ] **Step 3:** `git submodule add https://github.com/rohitg00/ai-engineering-from-scratch upstream`. Verify: `ls upstream/phases` lists 20 phase folders (`00-setup-and-tooling` … `19-capstone-projects`).
- [ ] **Step 4:** `README.md` in Vietnamese: purpose, how to resume on a new machine (clone `--recurse-submodules`, run `./setup.sh`, open Claude Code).
- [ ] **Step 5:** Run `gh auth status`; expected: logged in. Then `gh repo create ai-learning --public --source . --remote origin`. This publishes the repo; confirm with the user right before running it.
- [ ] **Step 6:** Commit and `git push -u origin main`. Verify: `gh repo view ai-learning --json visibility,url` shows PUBLIC.

### Task 2: Progress generator

**Files:**
- Create: `scripts/progress.py`, `tests/test_progress.py`, `PROGRESS.md` (generated)

**Interfaces:**
- Produces:
  - `list_lessons(upstream: Path) -> list[str]` — ordered lesson ids.
  - `parse_done(text: str) -> set[str]` — ids whose checkbox is `[x]`.
  - `render(lessons: list[str], done: set[str]) -> str` — Markdown: first line `Bài hiện tại: <id or "hoàn thành">`, then per-phase headings with `- [x] <id>` / `- [ ] <id>` lines.
  - `next_lesson(text: str) -> str | None` — first unchecked id.
  - CLI: `python scripts/progress.py regen` rewrites `PROGRESS.md` keeping done state; `python scripts/progress.py done <id>` checks that id then regenerates.

- [ ] **Step 1:** Write tests in `tests/test_progress.py` using a temp upstream tree: `test_ids_unique_when_numbers_repeat` (two phases each with `01-x`), `test_ignores_non_directories` (`README.md` in phase and `phases/`), `test_regen_keeps_done_when_new_lesson_inserted`, `test_next_lesson_is_first_unchecked`, `test_done_unknown_id_raises_ValueError`.
- [ ] **Step 2:** Run `pytest tests/test_progress.py -v`; expected FAIL (module missing).
- [ ] **Step 3:** Implement the four functions and CLI in `scripts/progress.py`; sort with plain string sort of directory names.
- [ ] **Step 4:** Run tests; expected all PASS.
- [ ] **Step 5:** Run `python scripts/progress.py regen`. Verify: `PROGRESS.md` first line is `Bài hiện tại: 00-setup-and-tooling/01-dev-environment` and the file has as many `- [ ]` lines as lesson directories under `upstream/phases` (compare with `find upstream/phases -mindepth 2 -maxdepth 2 -type d | wc -l`).
- [ ] **Step 6:** Commit `scripts/progress.py tests PROGRESS.md`.

### Task 3: Lesson scaffold

**Files:**
- Create: `scripts/scaffold.py`, `tests/test_scaffold.py`

**Interfaces:**
- Consumes: lesson id format from Task 2.
- Produces: `scaffold(lesson_id: str, root: Path) -> Path` creating `root/lessons/<id>/` with the four Markdown files (each starting with a Vietnamese heading naming the lesson and a link to `upstream/phases/<id>/`) and `code/.gitkeep`; returns the folder. Raises `FileExistsError` if the folder exists (never overwrite learner work). CLI: `python scripts/scaffold.py <id>`.

- [ ] **Step 1:** Tests: `test_creates_all_files`, `test_refuses_to_overwrite` (second call raises, file content unchanged).
- [ ] **Step 2:** Run; expect FAIL. Implement; run; expect PASS.
- [ ] **Step 3:** Commit.

### Task 4: Chat log exporter with redaction

**Files:**
- Create: `scripts/export_chat.py`, `tests/test_export_chat.py`

**Interfaces:**
- Produces:
  - `redact(text: str) -> str` — replaces with `[REDACTED]`: strings matching `sk-ant-[A-Za-z0-9_-]+`, `sk-[A-Za-z0-9]{20,}`, `AIza[0-9A-Za-z_-]{20,}`, `gh[pous]_[A-Za-z0-9]{20,}`, and email addresses.
  - `export(jsonl: Path, out: Path, max_tool_chars: int = 500) -> None` — writes Markdown with `## Người học` / `## Gia sư` sections from a Claude Code transcript; tool results longer than `max_tool_chars` are truncated with `… [đã cắt]`; all text passes through `redact`.
  - CLI: `python scripts/export_chat.py <session.jsonl> <out.md>`.

- [ ] **Step 1:** Inspect a real transcript first: `ls ~/.claude/projects/<thư-mục-dự-án>/*.jsonl`, open one, and note the message shape (role, content blocks of type text / tool_use / tool_result). Base the parser on what you see.
- [ ] **Step 2:** Tests: `test_redacts_each_key_pattern` (one assert per pattern above), `test_redacts_email`, `test_export_truncates_long_tool_output`, `test_export_skips_unknown_block_types_without_crashing`.
- [ ] **Step 3:** Run; expect FAIL. Implement; run; expect PASS.
- [ ] **Step 4:** Run the CLI on the current session transcript to a scratch path; grep the output for `@` and `sk-`; expected: no matches. Do not commit this scratch file.
- [ ] **Step 5:** Commit.

### Task 5: Teaching rules (`CLAUDE.md`)

**Files:**
- Create: `CLAUDE.md`

**Interfaces:**
- Consumes: `scripts/progress.py`, `scripts/scaffold.py`, `scripts/export_chat.py`.

- [ ] **Step 1:** Write `CLAUDE.md` in Vietnamese covering exactly: (a) on session start read `PROGRESS.md`, announce the current lesson, continue; (b) teach in Vietnamese for a complete beginner, English terms kept with explanation; (c) per-lesson flow: read `upstream/phases/<id>/` → scaffold → explain (goal, everyday analogy, vocabulary, step-by-step) → run code with the learner → quiz → write the four files → `progress.py done <id>` → `export_chat.py` into `nhat-ky-chat.md` → commit `lessons/` and `PROGRESS.md` → push; (d) never commit secrets; check `git diff --cached` for keys and emails before every commit (repo is public); (e) never skip or reorder lessons unless the learner asks.
- [ ] **Step 2:** Commit.

### Task 6: `setup.sh` and fresh-clone check

**Files:**
- Create: `setup.sh` (executable)

**Interfaces:**
- Produces: `./setup.sh` — runs `git submodule update --init --recursive`, creates `.venv`, installs `pytest`, runs `pytest -q`, prints the current lesson from `PROGRESS.md`. Exits non-zero if `upstream/phases` is missing afterwards.

- [ ] **Step 1:** Write `setup.sh` with `set -euo pipefail`.
- [ ] **Step 2:** Push, then in a scratch dir run `git clone --recurse-submodules <repo url> fresh && cd fresh && ./setup.sh`. Expected: tests pass and the output ends with `Bài hiện tại: 00-setup-and-tooling/01-dev-environment`.
- [ ] **Step 3:** Repeat without `--recurse-submodules`; expected: `setup.sh` initializes the submodule itself and still passes.
- [ ] **Step 4:** Commit and push.

### Task 7: DeepTutor setup (optional tool)

**Files:**
- Create: `deeptutor/docker-compose.yml`, `deeptutor/.env.example`, `deeptutor/README.md`

**Interfaces:**
- Consumes: gitignore entries from Task 1.

- [ ] **Step 1:** Look up the latest release tag at `https://github.com/HKUDS/DeepTutor/releases` and pin `ghcr.io/hkuds/deeptutor:<tag>` (not `latest`). Service maps `127.0.0.1:3782:3782` and volume `./data:/app/data`.
- [ ] **Step 2:** `.env.example` lists variable names only, no values. `README.md` in Vietnamese: start with `docker compose up`, add the Gemini or Claude key in Settings → Providers, load the Knowledge Base one phase at a time, keep keys out of git.
- [ ] **Step 3:** Run `docker compose config` in `deeptutor/`; expected: no errors. If Docker is unavailable, say so and skip the run.
- [ ] **Step 4:** Check how DeepTutor stores data under `deeptutor/data/` after first start; record in `deeptutor/README.md` whether anything is safe to commit (default: nothing).
- [ ] **Step 5:** Commit and push.

### Task 8: First-lesson dry run

- [ ] **Step 1:** Run `python scripts/scaffold.py 00-setup-and-tooling/01-dev-environment`; expected: folder with four files plus `code/`.
- [ ] **Step 2:** Confirm with the learner and begin teaching lesson 1 following `CLAUDE.md`.
