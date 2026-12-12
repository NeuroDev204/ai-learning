# Xoay nhiều API key Gemini trong DeepTutor — thiết kế ngắn

## Vì sao
Gói miễn phí Gemini hay trả lỗi 429. Sắp tới mỗi khái niệm sẽ tự có một hình, mỗi hình tốn thêm khoảng 2 lần gọi model, nên cần dùng nhiều key. Người học dán `key1,key2,key3` vào ô API key trong Providers.

## Hiện trạng (đã kiểm tra trên 1.7.5)
- `services/keypool.py` đã có `KeyPool`: dùng lần lượt từng key, key nào bị 429 hai lần thì nghỉ 60 giây. Client agentic, provider openai-compat và embedding đều đã dùng nó khi `api_key` là **danh sách**.
- `provider_links.resolve_profile_provider` chép nguyên `api_key` của connection sang profile.
- `provider_runtime._as_api_key` chỉ nhận danh sách. Chuỗi `"a,b,c"` bị coi là 1 key.
- Đã thử trong bộ nhớ: đưa danh sách vào thì LLM và embedding đều nhận 3 key. Đưa chuỗi thì chỉ nhận 1 key. Thêm bước tách chuỗi thì nhận đủ 3 key.

## Các cách đã cân nhắc
1. **Proxy riêng trong container:** đứng trước Gemini và đổi key khi gặp 429. Bị loại vì phải thêm một service và tự chuyển tiếp luồng stream.
2. **Vá thẳng vào DeepTutor (đã chọn):** chỉ cần tách chuỗi trong `_as_api_key`, vì phần xoay key DeepTutor đã có sẵn.
3. **Sửa giao diện để nhập nhiều dòng:** không cần, vì nhập phân cách bằng dấu phẩy là đủ.

## Thiết kế
- `_as_api_key`: chuỗi nào chứa `,` thì tách theo dấu phẩy, bỏ khoảng trắng và bỏ phần rỗng. Mọi trường hợp khác giữ nguyên như cũ.
- Script `scripts/deeptutor_patch_py.py`, làm giống `deeptutor_patch_web.py`:
  1. Lấy file gốc từ container.
  2. Thay đúng 1 chỗ. Không thấy hoặc thấy nhiều hơn 1 chỗ thì báo lỗi.
  3. Ghi ra `deeptutor/patches/provider_runtime.py`.
- `docker-compose.yml` mount file đó đè lên `/app/deeptutor/services/config/provider_runtime.py`, ở chế độ chỉ đọc.
- Test cho các đầu vào: `"a,b"`, `" a , b ,"`, `"a"`, `""`, `None`, danh sách.

## Ngoài phạm vi
TTS, STT, tạo ảnh, tạo video và search vẫn dùng 1 key.

## Ràng buộc
- Không in ra và không commit key thật.
- Mỗi key phải thuộc một project AI Studio khác nhau, vì Google tính hạn mức theo project.
