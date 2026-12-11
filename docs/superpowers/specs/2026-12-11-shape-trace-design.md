# Shape trace trong chat DeepTutor — thiết kế ngắn

## Ý định
Người học muốn khi gia sư giảng code thì **tự động** thấy code chạy ra sao, ngay trong chat, không phải chuyển chế độ.
**Người học không phải hỏi:** hình tự xuất hiện khi gia sư đang giảng theo trình tự bài (người học chỉ nói "tiếp", "ok"...). Lý thuyết cũng vậy: mỗi khái niệm mới tự có ví dụ đời thường + một hình.
Bước 1 (tài liệu này): shape của tensor sau mỗi dòng, số liệu lấy từ chạy thật.
Bước 2 (sau): xem từng dòng + giá trị biến, bấm "Tiếp" — thiết kế riêng, có thể là trang riêng vì chat không có nút bấm.

## Mục tiêu / không làm / phản mục tiêu
- Mục tiêu: gia sư giảng code numpy thì tự chạy code, vẽ sơ đồ mermaid các bước shape ngay trong câu trả lời.
- Chạy được cả code gốc của bài (`/app/curriculum/upstream/...`) lẫn code người học dán vào chat.
- Không làm: bấm từng bước, giá trị từng biến (bước 2); PyTorch (chưa cài trong container — tracer vẫn nhận mọi object có `.shape`).
- Phản mục tiêu: người học phải tự yêu cầu mới có hình; shape bịa (không chạy thật); output dài làm loãng câu trả lời; tracer in ra đường dẫn máy hoặc dữ liệu riêng.

## Ràng buộc (đã kiểm tra)
- Chat DeepTutor chỉ vẽ inline ` ```mermaid `, ` ```flow `, ` ```seq `, ` ```ggbscript `; không gọi được visualizer.
- Chat có công cụ `exec` (Python 3, numpy 2.4, timeout 30 s, chạy trong workspace riêng của lượt chat).
- Container chỉ mount `upstream/`, `lessons/`, `PROGRESS.md` (read-only) ở `/app/curriculum`.
- Model là `gemini-3.5-flash-lite`: lệnh phải ngắn, kết quả nên chép được nguyên văn.
- `RULES` vào mọi lượt chat; test giữ ≤ 10 dòng (hiện 8).

## Cách đã chọn (người học chọn "cách 1")
- **Cách 1 (chọn):** gia sư gọi `exec` chạy tracer → tracer in sẵn khối mermaid → gia sư chép vào câu trả lời. Tự động, trong chat, số thật; nhược: model có thể quên gọi, sơ đồ tĩnh.
- Cách 2 (không chọn): làm sẵn trang `hinh/shape-trace.html` mỗi bài lúc sync. Chắc chắn, bấm được, nhưng nằm ngoài chat và không chạy được code người học tự viết.
- Cách 3 (loại): visualizer ở chế độ Visualize — model không chạy được code ở đó, phải bịa shape.

## Thiết kế
1. `deeptutor/tutor_tools/shape_trace.py`, mount read-only vào `/app/curriculum/tools` (thêm một dòng volume trong `deeptutor/docker-compose.yml`, tạo lại container).
2. API: `show(path=None, code=None, func=None, limit=40)` in ra:
   - khối ` ```mermaid ` `flowchart TD`, mỗi nút = `dòng code (rút gọn ≤ 48 ký tự)` + `tên (shape)`;
   - không in gì khác ngoài một dòng tóm tắt khi có lỗi (tên lỗi + số dòng) — lỗi của code người học là bài học, không giấu.
   Dùng trong `exec`: `import sys; sys.path.insert(0, "/app/curriculum/tools"); from shape_trace import show; show(path=".../tensors.py", func="demo_attention_einsum")`.
3. Cách bắt shape: `sys.settrace`, chỉ frame thuộc file/code đang xét; sau mỗi dòng so biến cục bộ, ghi biến **mới hoặc đổi shape** nếu có `.shape` là tuple số nguyên. Stdout của code bị nuốt (chỉ giữ output của tracer). `func` chỉ định thì chỉ chạy hàm đó sau khi nạp module; không chỉ định thì chạy cả file như `__main__`.
4. Giới hạn: tối đa `limit` bước (ghi "… còn N bước"), nhãn được thoát ký tự cho mermaid (`"` → `#quot;`), đường dẫn file không xuất hiện trong output.
5. `RULES` (sửa dòng "Khi khái niệm cần hình", viết thành việc **chủ động**, không chờ người học hỏi):
   - mỗi khái niệm mới: ví dụ đời thường + một hình (mermaid; hàm có tham số thì ` ```ggbscript ` nếu GeoGebra hiện được — kiểm tra một lần trong UI);
   - mỗi khi câu trả lời có code numpy (code của bài hoặc người học dán): **trước khi** giải thích, gọi `exec` với đúng câu lệnh trên rồi chép nguyên khối mermaid, kèm một câu nói shape đổi ở đâu.
6. Test: `tests/test_shape_trace.py` — attention mini (shape `(2,8,64)` → `(2,4,8,16)` → `(2,4,8,8)`), hàm chỉ định, code chuỗi, lỗi code, giới hạn bước, thoát nhãn; `test_rules_ask_for_visuals` thêm `shape_trace`.
7. Kiểm tra thật bằng câu **không nhắc tới hình**: `deeptutor_cli run chat` với "tiếp tục bài 12, phần attention bằng einsum" → có gọi `exec`, câu trả lời có mermaid chứa `(2, 4, 8, 8)`. Thử 3 lần; dưới 2/3 lần tự gọi thì báo người học (flash-lite có thể không đủ chủ động).

## Để người làm tự quyết
Kiểu hình nút mermaid, cách rút gọn dòng code, tên biến tạm bị bỏ qua (`_`, biến lặp).
