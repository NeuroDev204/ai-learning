# Làm đẹp hình + chuyển động từng bước

## Vì sao
Người học thấy hình "vẫn còn xấu" và muốn "động được": chạy thuật toán có nút xem từng bước nó di chuyển thế nào.
Người học có ADHD, chưa có nền AI: hình phải ít chữ, nhìn là hiểu, chuyển động phải mang ý nghĩa (không trang trí).

## Đã quyết (cùng người học, qua wireframe)
- **Phong cách v2 tối giản** (`.superpowers/brainstorm/*/content/wireframes-v2.html`, đã duyệt "A C" rồi "ok"):
  nền sáng, ít khung, ít chữ; màu chỉ nằm ở **con số** của shape theo chiều:
  batch `#64748b`, seq `#2563eb`, head `#7c3aed`, d `#16a34a`; **cam `#ea580c` = chỗ đổi / đang chọn**.
  Font chữ hệ thống, số dùng monospace. Nút phụ thành link chữ nhỏ.
- **Chuyển động theo ý nghĩa (kiểu A)**, không phải chạy code từng dòng (kiểu B: để sau, không làm ở đây).
- **Cách 1**: thêm chuyển động vào 3 hình đã có + làm đẹp cả 4; không làm hình "đa năng", không dùng Math Animator.

## Phạm vi
1. **Bộ điều khiển chung** ⏮ ◀ ⏯ ▶ + thanh tiến trình + nhãn "bước k/N". Phím ←/→/Space. Tốc độ tự chạy cố định
   (builder chọn, khoảng 0.5–1 s/bước). `prefers-reduced-motion`: không tween, nhảy thẳng tới trạng thái của bước.
2. **tensor_explorer** (Visualize, iframe sandbox):
   - Làm đẹp theo v2: shape là số màu (`2×3×4`), ô xám nhạt, ô chọn cam ở cả lưới lẫn hàng bộ nhớ,
     công thức offset một dòng có số màu theo chiều, nút thành link (reshape/transpose/về ban đầu/hỏi gia sư),
     bấm reshape/transpose mới hiện ô nhập. Bớt chữ giải thích.
   - Chuyển động: sau reshape/transpose, player có N bước = số phần tử; **bước k đưa phần tử có offset bộ nhớ k
     từ chỗ cũ bay sang chỗ mới** (các phần tử < k đã ở chỗ mới). ⏯ chạy hết, ⏮ về bố cục cũ.
     Mục đích: thấy reshape giữ thứ tự bộ nhớ, transpose thì không.
     *(Quyết của Claude)* "phần tử thứ k" = phần tử thứ k theo **thứ tự đọc (row-major) của hình mới**; ô bộ nhớ của nó
     sáng cam cùng lúc → reshape thì cam chạy đều 0,1,2…, transpose thì cam nhảy lung tung. Hàng bộ nhớ không đổi chỗ,
     trừ khi reshape phải copy: khi đó thêm **một bước cuối "copy"** sắp lại hàng bộ nhớ.
     Tensor lớn: N ≤ 24 thì mỗi bước một phần tử; lớn hơn thì mỗi bước một hàng (chiều cuối). Tự chạy hết ≤ ~10 s.
3. **slider_plot** (Visualize):
   - Làm đẹp theo v2: số trục ≥ 12px đọc được, nhãn `y`/`y'` ngay trên đường (bỏ chú thích riêng),
     thanh trượt mỗi tham số một hàng, giá trị số đậm bên phải.
   - Chế độ gradient descent **tùy chọn**: thêm trường `descent` vào payload, không có thì hình chạy như cũ
     (payload cũ vẫn hợp lệ). Quả bóng cam ở `x0`, mỗi bước `x ← x − lr·f'(x)` (đạo hàm số), để lại vệt các điểm cũ,
     dòng đọc "bước k · x = … · f(x) = …". Nếu `lr` là tên một tham số thì kéo thanh trượt đó chạy lại từ đầu.
     Bóng ra ngoài `x_range` hoặc f không hữu hạn → dừng, ghi "lr quá lớn: bóng văng ra ngoài".
     Schema đề xuất: `descent: {x0: number, lr: number | <tên tham số>, steps: integer 1..100}`.
     *(Quyết của Claude)* Sửa cả `prompt` trong `visualizer.json` (hiện ghi "Không thêm khoá khác") để gia sư biết dùng
     `descent`, kèm ví dụ `lr` là một tham số có thanh trượt. Giữ `params` tối thiểu 1 (luôn có thanh `lr`).
4. **Sơ đồ attention bài 12** (`lessons/01-math-foundations/12-tensor-operations/hinh/attention-shapes.html`):
   - Viết lại thành **một file HTML tĩnh tự chứa, không React Flow, không bước build** (hiện 508 KB, nguồn chỉ nằm ở
     scratchpad sẽ mất). Giữ dữ liệu 12 bước và các cạnh hiện có (B=2, T=8, E=64, H=4, D=16; Q/K/V ba hàng).
   - Làm đẹp theo v2: mỗi bước chỉ tên + shape số màu, không khung; bước đổi shape gạch chân cam;
     nhãn phép tính trên mũi tên hiện khi rê chuột/bấm.
   - Chuyển động: ▶ đi theo đường query qua từng bước; ở bước đổi shape, số tách/gộp có chuyển động
     (vd `64` tách thành `4` và `16`), kèm một câu vì sao. Bấm một bước nhảy tới bước đó.
   - *(Quyết của Claude)* Player có **12 bước theo thứ tự dữ liệu** (X, Q, K, V, 3 bước tách head, điểm, trọng số,
     kết quả, gộp, đầu ra); bấm bất kỳ bước nào (kể cả K/V) là nhảy tới. Phần giải thích hiện có (`what`/`why`/`code`)
     giữ lại, chỉ hiện ở một ô dưới sơ đồ cho bước đang chọn. **Bỏ 3 tab** (Toàn bộ / Tách và gộp head / Điểm → trọng số):
     player thay vai trò đó.
5. **Mermaid trong chat** (không chuyển động được):
   - `shape_trace.to_mermaid` gắn `classDef`: khung nền trắng viền xám mảnh; bước có shape đổi viền cam nền cam nhạt.
     *(Quyết của Claude)* "đổi" = shape khác **bước ngay trước** trong chuỗi (bước đầu không tô).
   - RULES gia sư thêm vào câu hình hiện có: bước quan trọng tô bằng `classDef chg stroke:#ea580c,fill:#fff7ed`.
     Giữ RULES ≤ 10 dòng (test hiện có).

## Ràng buộc
- Visualizer chạy trong iframe `sandbox="allow-scripts"` (opaque origin): **không thư viện ngoài, không CDN**,
  mọi CSS/JS được `scripts/visualizers_install.py` inline vào `index.html`. Vẫn nhận payload bọc `{format, data}`
  và gửi `deeptutor:visualization:resize` đồng bộ (không rAF).
- Code chung (player, bảng màu) đặt ở **một** nơi: `deeptutor/visualizers/_shared/`; installer inline được file từ đó
  và không coi `_shared` là một visualizer. Trang attention tự chứa nên mang bản sao: **test so bản sao khớp file gốc**.
- Logic thuần (đường đi descent, phần tử nào ở đâu tại bước k, máy trạng thái player) có test `node --test`;
  `pytest` cho installer và `to_mermaid`. Kiểm tra mắt bằng ảnh chụp Edge headless (profile mới mỗi lần).
- Repo công khai: không key, email, đường dẫn `/home/`. Không sửa `upstream/`.
- Sau khi cài lại visualizer: cache trình duyệt 5 phút, người học cần Ctrl+Shift+R.

## Không làm
- Chạy code từng dòng kiểu Python Tutor (B), nền tối, video Math Animator.
- Bật lại lệnh exec/shape_trace tự động trong RULES (đang tạm gỡ, chờ quyết định riêng).
- Visualizer mới hay chuyển động cho bài 13+ (làm dần khi tới bài).

## Thất bại dù chạy được nếu
- Chuyển động dài/rối khiến người học phải chờ: mỗi bước ≤ ~1 s, luôn bấm ▶ để nhảy được, ⏮ về ngay.
- Payload cũ của gia sư (không có `descent`) bị từ chối hoặc vẽ khác đi.
- Hình đẹp ở 1000px nhưng vỡ ở khung chat hẹp (~340px): phải dùng được ở cả hai.

## Để builder quyết
Thời gian tween, đường bay (thẳng/cong), cách cắt chữ dài, bố cục chính xác ở màn hẹp, tên file trong `_shared/`,
cách vẽ chuyển động tách/gộp số trong attention.

## Approaches đã cân nhắc
1. **Thêm chuyển động vào 3 hình có sẵn + làm đẹp cả 4** — chọn: dùng lại cái đang chạy, gia sư vẫn gọi như cũ.
2. Hình "đa năng", gia sư tự mô tả khung hình — bỏ: flash-lite viết khung hình dễ sai (đã thấy khi thử exec).
3. Math Animator (video) của DeepTutor — bỏ: không bấm từng bước được, tốn nhiều lượt Gemini, render chậm.
