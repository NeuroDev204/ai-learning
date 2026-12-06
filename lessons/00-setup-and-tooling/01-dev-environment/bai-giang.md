# Bài 1: Môi trường phát triển (Dev Environment)

Bài gốc: upstream/phases/00-setup-and-tooling/01-dev-environment/ · Loại: Build · Thời lượng: ~45 phút

## Mục tiêu
- Hiểu "môi trường phát triển AI" gồm 4 tầng, cài từ dưới lên.
- Biết vai trò của Python, Node.js, Rust, Julia trong giáo trình và công cụ quản lý gói của từng ngôn ngữ.
- Kiểm tra máy đã sẵn sàng bằng script `verify.py`.
- Biết GPU (CUDA/MPS) dùng để làm gì và kiểm tra thế nào.

## Vì sao bài này tồn tại
Giáo trình có hơn 500 bài. Nếu máy cài sai, mỗi bài sẽ biến thành cuộc chiến với lỗi cài đặt (lỗi import, xung đột phiên bản, thiếu driver CUDA) thay vì học. Làm đúng một lần để về sau không phải sửa.

## Khái niệm: 4 tầng
Ví dụ đời thường: xây nhà.
1. **Nền móng hệ thống** (OS, shell, git, editor, driver GPU) = nền đất và móng.
2. **Trình quản lý gói** (uv, pnpm, cargo, juliaup) = kho vật liệu: tải đúng loại, đúng số lượng, đúng phiên bản.
3. **Runtime ngôn ngữ** (Python 3.11+, Node 20+, Rust, Julia) = máy móc để thi công.
4. **Thư viện AI/ML** (PyTorch, JAX, transformers) = bộ nội thất làm sẵn, dùng lên cao nhất.

Cài từ dưới lên vì tầng trên phụ thuộc tầng dưới.

## Thuật ngữ
| Thuật ngữ | Giải thích |
|---|---|
| Runtime | Chương trình chạy mã của một ngôn ngữ (Python interpreter, Node.js) |
| Package manager | Công cụ tải và quản lý thư viện |
| Virtual environment (venv) | "Hộp riêng" cho mỗi dự án, thư viện cài trong hộp không ảnh hưởng máy hay dự án khác |
| `uv` | Trình quản lý gói Python rất nhanh (nhanh hơn pip 10-100 lần), tự tạo venv |
| CUDA | Nền tảng của NVIDIA để chạy tính toán trên GPU |
| MPS | Phiên bản tương đương trên máy Mac Apple Silicon |
| GPU | Chip làm hàng nghìn phép tính song song, nên huấn luyện AI nhanh hơn CPU rất nhiều |

## Vai trò từng ngôn ngữ trong giáo trình
| Ngôn ngữ | Dùng ở | Quản lý gói |
|---|---|---|
| Python | Phase 1-12 (ML, DL, NLP, Vision, Audio, LLM) | uv |
| TypeScript | Phase 13-17 (công cụ, agent, hạ tầng) | pnpm |
| Rust | Phase 12, 15-17 (hệ thống cần hiệu năng) | cargo |
| Julia | Phase 1 (toán nền tảng) | Pkg |

## Các bước cài (tham khảo, từ bài gốc)
1. Nền móng: Ubuntu/Debian: `sudo apt update && sudo apt install -y build-essential git curl wget unzip`.
2. Python + uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`, `uv python install 3.12`, `uv venv`, `source .venv/bin/activate`, `uv pip install numpy matplotlib jupyter`.
3. Node.js + pnpm: cài `fnm`, `fnm install 22`, `npm install -g pnpm`.
4. Rust: rustup (`https://sh.rustup.rs`).
5. Julia (tùy chọn): `https://install.julialang.org`.
6. GPU NVIDIA: `nvidia-smi`, rồi cài PyTorch bản CUDA. Mac: cài PyTorch bản thường, dùng MPS.
7. Kiểm tra: chạy `verify.py --route beginner` ở thư mục gốc repo giáo trình.

## Kết quả trên máy của người học (2026-12-06)
- Python 3.14.4, Node v22.23.5, Rust 1.100.1, uv 0.13.10, Git 2.53.0: đã có.
- Julia: chưa cài (tùy chọn, chỉ cần ở phần toán Phase 1).
- GPU: NVIDIA GeForce RTX 3050 Laptop.
- `verify.py --route beginner`: 2/2 kiểm tra đạt, sẵn sàng bắt đầu.
