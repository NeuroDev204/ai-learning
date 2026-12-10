# DeepTutor + Gemini — kế hoạch triển khai

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** DeepTutor chạy bằng Gemini làm gia sư chính và truy cập được qua Cloudflare Tunnel có đăng nhập. Một script dùng Gemini để biến chat đã xuất thành ghi chú, ôn tập, nhật ký, rồi đánh dấu tiến độ.

**Architecture:** Thêm script `scripts/ghi_chu_gemini.py`, chỉ dùng thư viện chuẩn, gọi lại `scaffold()`, `redact()` và `mark_done()` đã có. Trong `deeptutor/docker-compose.yml`, bật đăng nhập cho DeepTutor và thêm service `cloudflared` nằm sau profile `tunnel`.

**Tech Stack:** Python 3 (stdlib, unittest), Gemini REST API `v1beta generateContent`, Docker Compose, `cloudflare/cloudflared`.

**Spec:** `docs/superpowers/specs/2026-12-10-deeptutor-gemini-design.md`

## Global Constraints
- Repo công khai. Không commit `.env`, key, email hay `/home/<user>`. Mọi chữ ghi ra `lessons/` phải đi qua `export_chat.redact()`.
- Không thêm dependency Python, không sửa `upstream/`.
- Không ghi đè file có nội dung, nghĩa là file dài hơn 3 dòng (cùng quy tắc với `export_chat.py`).
- Model mặc định là `gemini-2.5-flash`, đổi được bằng `GEMINI_MODEL`. Key lấy từ `GEMINI_API_KEY` trong `.env` ở gốc repo, hoặc từ biến môi trường.
- Script không tự commit hay push.
- Giữ image `ghcr.io/hkuds/deeptutor:1.7.5` và port `127.0.0.1:3782:3782`.

## Review Focus
- Gemini lỗi (429 hết hạn mức, JSON hỏng, thiếu key): không được ghi file nào hay đánh dấu xong; báo lỗi rõ bằng tiếng Việt. → Task 1 `test_gemini_failure_writes_nothing`, `test_missing_key_message`.
- Chạy lại script cho bài đã có ghi chú: từ chối trước khi gọi Gemini, để không tốn quota. → Task 1 `test_refuses_when_notes_exist`.
- Key hoặc email nằm trong chat, hoặc Gemini chép lại key vào ghi chú: phải bị che. → Task 1 `test_redacts_chat_and_output`.
- Bài chưa có thư mục, ví dụ bài mới học hẳn trong DeepTutor: tự scaffold. → Task 1 `test_scaffolds_missing_lesson`.
- Chưa có subdomain hoặc token mà `cloudflared` lặp vô hạn: chỉ chạy khi có `--profile tunnel`. → Task 2 bước kiểm tra `docker compose config`.

---

### Task 1: Script ghi chú bằng Gemini

**Files:**
- Create: `scripts/ghi_chu_gemini.py`
- Create: `tests/test_ghi_chu_gemini.py` (cùng kiểu với `tests/test_export_chat.py`: `sys.path.insert` vào `scripts`, dùng `unittest`)
- Create: `.env.example` (gốc repo). Hai dòng `GEMINI_API_KEY=` và `GEMINI_MODEL=gemini-2.5-flash`, kèm một dòng chú thích nói file này phải copy thành `.env`. `.gitignore` đã có sẵn `!.env.example`.

**Interfaces:**
- Consumes: `scaffold.scaffold(lesson_id: str, root: Path) -> Path`, `export_chat.redact(text: str) -> str`, `progress.mark_done(upstream: Path, path: Path, lesson_id: str) -> str`.
- Produces:
  - `load_key(env_path: Path) -> tuple[str, str]`: trả về `(key, model)`. Biến môi trường được ưu tiên hơn file `.env`. Thiếu key thì `SystemExit` với thông báo có chữ `GEMINI_API_KEY`.
  - `build_prompt(lesson_id: str, chat_md: str, today: str) -> str`.
  - `call_gemini(prompt: str, key: str, model: str) -> dict`: gọi POST `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` với header `x-goog-api-key` và `generationConfig.responseMimeType = "application/json"`. Trả về JSON đã parse từ `candidates[0].content.parts[0].text`, có hai khoá `ghi_chu` và `on_tap` (Markdown). Gặp `HTTPError` thì `SystemExit` kèm mã lỗi; riêng 429 thì báo "hết hạn mức Gemini, thử lại sau".
  - `run(lesson_id: str, chat_path: Path, root: Path, upstream: Path, progress_path: Path, call=call_gemini, key: str = "", model: str = "", today: str = "") -> Path`: trả về thư mục bài.
  - CLI: `python3 scripts/ghi_chu_gemini.py <phase>/<bài> <chat.md>`.

Thứ tự trong `run` là bắt buộc, để không ghi nửa chừng và không tốn quota vô ích:
1. Nếu thư mục bài chưa có thì scaffold.
2. Nếu `ghi-chu.md`, `on-tap.md` hoặc `nhat-ky-chat.md` có nội dung (dài hơn 3 dòng) thì `FileExistsError`. Không gọi Gemini.
3. Gọi `redact` cho chat.
4. Gọi `call(build_prompt(...), key, model)`. Kết quả thiếu khoá thì `SystemExit`.
5. Gọi `redact` cho hai kết quả, rồi ghi `ghi-chu.md`, `on-tap.md` và `nhat-ky-chat.md` (chat đã che).
6. Gọi `mark_done`.
CLI in thêm `git add lessons/<id> PROGRESS.md` và nhắc người học xem `git diff --cached` trước khi commit.

Prompt (viết bằng tiếng Việt) phải yêu cầu:
- `ghi_chu` bắt đầu bằng `# Ghi chú: <id>`, có mục `## Trạng thái hiện tại (<today>)` và mục `## Lỗi người học gặp`.
- `on_tap` bắt đầu bằng `# Ôn tập: <id>`, gồm câu hỏi ôn kèm đáp án.
- Chỉ dựa trên nội dung chat, không bịa thêm.

- [ ] **Step 1: Viết test (thất bại)** trong `tests/test_ghi_chu_gemini.py`. Dùng thư mục tạm có `upstream/phases/00-a/01-x` (tạo cây như `make_tree` trong `test_progress.py`), một `PROGRESS.md` sinh bằng `progress.regen`, và hàm giả `fake(prompt, key, model)` trả về `{"ghi_chu": "# Ghi chú\nA", "on_tap": "# Ôn tập\nB"}`, đồng thời ghi lại số lần được gọi.
  - `test_writes_three_files_and_marks_done`: `ghi-chu.md` chứa `"A"`, `on-tap.md` chứa `"B"`, `nhat-ky-chat.md` chứa nội dung chat, `PROGRESS.md` có `"- [x] 00-a/01-x"`.
  - `test_scaffolds_missing_lesson`: thư mục bài chưa có, sau `run` thì có `code/`.
  - `test_refuses_when_notes_exist`: `ghi-chu.md` có 5 dòng thì `assertRaises(FileExistsError)`, số lần gọi `fake` bằng 0, file giữ nguyên.
  - `test_redacts_chat_and_output`: chat chứa `"AIza" + "B"*30` và `a.b@x.vn`; `fake` trả `ghi_chu` chứa `"AIza" + "C"*30`. Kiểm tra không file nào trong thư mục bài chứa `"AIza"` hay `"a.b@x.vn"`, và prompt mà `fake` nhận cũng không chứa.
  - `test_gemini_failure_writes_nothing`: `fake` ném `SystemExit` thì `assertRaises(SystemExit)`; `ghi-chu.md` vẫn là bản scaffold (3 dòng trở xuống) và `PROGRESS.md` không có `[x]`.
  - `test_missing_key_message`: `.env` rỗng và không có biến môi trường (dùng `unittest.mock.patch.dict(os.environ, {}, clear=True)`) thì `load_key` gây `SystemExit`, thông báo chứa `"GEMINI_API_KEY"`.
  - `test_prompt_has_structure`: `build_prompt("00-a/01-x", "chat", "2026-12-10")` chứa `"00-a/01-x"`, `"Trạng thái hiện tại (2026-12-10)"` và `"Lỗi người học gặp"`.
- [ ] **Step 2: Chạy** `python3 -m unittest tests.test_ghi_chu_gemini -v`. Kỳ vọng: lỗi `ModuleNotFoundError: ghi_chu_gemini`.
- [ ] **Step 3: Viết `scripts/ghi_chu_gemini.py`** theo đúng Interfaces ở trên. Đọc `.env` bằng cách tách từng dòng `KEY=VALUE`, bỏ dòng bắt đầu bằng `#`, không dùng `python-dotenv`. Đặt `ROOT`, `UPSTREAM`, `PROGRESS` như trong `progress.py`.
- [ ] **Step 4: Chạy** `python3 -m unittest discover tests -v`. Kỳ vọng: tất cả PASS, kể cả các test cũ.
- [ ] **Step 5: Kiểm tra thật (chỉ khi có key trong `.env`, nếu không thì bỏ qua và ghi rõ là đã bỏ qua):** gọi `call_gemini` với một prompt ngắn yêu cầu trả `{"ghi_chu":"x","on_tap":"y"}`. Kỳ vọng nhận được một dict có đủ hai khoá.
- [ ] **Step 6: Commit** `scripts/ghi_chu_gemini.py tests/test_ghi_chu_gemini.py .env.example` với message `feat: ghi_chu_gemini.py tạo ghi chú từ chat DeepTutor bằng Gemini`.

### Task 2: DeepTutor có đăng nhập, Cloudflare Tunnel và tài liệu

**Files:**
- Modify: `deeptutor/docker-compose.yml`
- Modify: `deeptutor/.env.example`
- Modify: `deeptutor/README.md`
- Modify: `CLAUDE.md`, chỉ thêm một mục ngắn ở đầu.

**Interfaces:**
- Consumes: Task 1 CLI `python3 scripts/ghi_chu_gemini.py <id> <chat.md>`.
- Produces: `docker compose up -d` chạy DeepTutor tại máy; `docker compose --profile tunnel up -d` chạy thêm tunnel.

- [ ] **Step 1: Sửa `docker-compose.yml`:**
  - Service `deeptutor`: thêm `environment: DEEPTUTOR_AUTH_ENABLED: "true"` (ghi cứng, không đọc từ `.env`, để không thể vô tình tắt).
  - Thêm service `cloudflared`: `image: cloudflare/cloudflared:<tag ổn định mới nhất trên Docker Hub, ghim cụ thể, không dùng latest>`, `command: tunnel --no-autoupdate run`, `environment: TUNNEL_TOKEN: ${TUNNEL_TOKEN:?đặt TUNNEL_TOKEN trong deeptutor/.env}`, `depends_on: [deeptutor]`, `restart: unless-stopped`, `profiles: ["tunnel"]`. Không có `ports`.
- [ ] **Step 2: Thêm vào `deeptutor/.env.example`** dòng `TUNNEL_TOKEN=`, kèm một dòng chú thích nói token lấy ở Cloudflare Zero Trust → Networks → Tunnels.
- [ ] **Step 3: Kiểm tra cấu hình:**
  - `cd deeptutor && docker compose config`: kỳ vọng thành công và không có service `cloudflared`.
  - `TUNNEL_TOKEN=x docker compose --profile tunnel config`: kỳ vọng có `cloudflared` và không có `ports` cho service này.
- [ ] **Step 4: Kiểm tra đăng nhập thật.** Chạy `docker compose up -d` (sẽ kéo image, mất vài phút), rồi `curl -s 127.0.0.1:3782/api/auth/status`. Kỳ vọng thấy `"enabled":true`. Nếu tên biến không có tác dụng, tìm tên đúng trong `deeptutor/api` ở tag `v1.7.5` rồi sửa Step 1. Ghi lại cách tạo tài khoản admin đầu tiên (màn hình đăng ký đầu tiên hay lệnh CLI) để đưa vào README.
- [ ] **Step 5: Viết lại `deeptutor/README.md`** (tiếng Việt), gồm các mục:
  - DeepTutor + Gemini là gia sư chính.
  - Chạy tại máy, nhập key Gemini ở Settings → Providers, tạo tài khoản admin (theo Step 4).
  - Truy cập từ ngoài: tạo tunnel, public hostname `<subdomain>` trỏ tới `http://deeptutor:3782`, đặt `TUNNEL_TOKEN` trong `deeptutor/.env`, chạy `docker compose --profile tunnel up -d`. Khuyên bật Cloudflare Access: Application loại self-hosted, policy chỉ cho email của mình, đăng nhập bằng mã OTP.
  - Cuối mỗi bài: xuất chat ra Markdown trong DeepTutor, chạy `python3 scripts/ghi_chu_gemini.py <id> <chat.md>`, xem `git diff --cached`, rồi commit và push.
  - Cảnh báo không bao giờ tắt `DEEPTUTOR_AUTH_ENABLED` khi đang bật tunnel.
- [ ] **Step 6: Thêm vào đầu `CLAUDE.md`** (ngay dưới tiêu đề) mục `## Chế độ hiện tại`, gồm một câu: "Gia sư chính là DeepTutor + Gemini (xem `deeptutor/README.md`); Claude chỉ làm việc khi người học gọi, không tự bắt đầu giảng."
- [ ] **Step 7: Commit** `deeptutor/ CLAUDE.md` (kiểm tra `git status` không có `deeptutor/.env` hay `deeptutor/data/`) với message `feat: DeepTutor bật đăng nhập + cloudflared tunnel, hướng dẫn học bằng Gemini`.
