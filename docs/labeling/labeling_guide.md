# Hướng dẫn gán nhãn (TH-13, bản nháp chờ nhóm duyệt)

Áp dụng cho DSC-AI-01 (tóm tắt có trích dẫn) và DSC-AI-02 (trích Action/Owner/Due/Status).

## 1. Quy tắc chung
- Dữ liệu tiếng Việt và tiếng Anh, nguồn hợp pháp, ghi rõ license.
- Ẩn danh PII trước khi gán nhãn và chia split.
- Chỉ dùng tin nhắn có trước mốc cutoff.
- Không dùng tin đã xóa làm bằng chứng.
- Mỗi kết luận phải có `message_ids`, chỉ liệt kê các tin thật sự cần để chứng minh.
- Không dùng model hay API LLM để tạo nhãn test.

## 2. Bốn nhãn

| Nhãn | Định nghĩa | Ví dụ |
|---|---|---|
| positive | Có bằng chứng rõ ràng xác nhận thông tin hoặc công việc cần trích xuất. | Bình xác nhận sẽ gửi báo cáo. |
| negative | Có đủ thông tin để kết luận không tồn tại thông tin hoặc công việc phù hợp tiêu chí. | An chỉ hỏi "Ai rảnh làm slide?" và không có ai nhận. |
| unknown | Không đủ dữ liệu để kết luận đúng hay sai. | Không biết người được giao nhiệm vụ là ai. |
| abstained | Người gán nhãn chủ động không đưa ra kết luận do dữ liệu lỗi, mâu thuẫn nghiêm trọng hoặc không thể đánh giá theo quy tắc hiện tại. | Các tin nhắn mâu thuẫn và không xác định được quyết định cuối cùng. |

Lưu ý:
- Không dùng negative chỉ vì không tìm thấy bằng chứng.
- Không dùng unknown thay cho abstained.
- Mọi nhãn phải có căn cứ từ dữ liệu gốc.
- Không sử dụng kết quả AI/LLM làm ground truth cho tập test.

## 3. DSC-AI-01: tóm tắt có trích dẫn
- Mỗi ý là một khẳng định, kèm `message_ids` và đoạn trích dẫn (citation span).
- Không thêm thông tin ngoài thread.
- Trộn nhiều chủ đề: tách mỗi chủ đề thành ý riêng.
- Quyết định bị sửa: lấy quyết định mới nhất, trích cả tin sửa.
- Thành viên mất quyền: **nhóm cần chốt** có được dùng tin của họ không.

## 4. DSC-AI-02: trích việc
Mỗi việc gồm:
- `action`: đoạn văn bản mô tả việc
- `assignee`: user ID người làm; chưa rõ thì `unknown`
- `due`: ISO 8601 có múi giờ; không có hạn thì `null`
- `status`: xem bảng dưới
- `message_ids`

| status | Ý nghĩa |
|---|---|
| proposed | Mới đề nghị, chưa ai nhận |
| agreed | Đã nhận hoặc chốt |
| cancelled | Đã hủy |
| done | Đã hoàn thành |

- Ngày tương đối ("mai", "thứ Sáu") tính từ thời gian và múi giờ của tin đó.
- Đổi deadline: lấy hạn mới nhất đã được chốt.
- Người được giao không bị @mention vẫn gán nếu ngữ cảnh đủ rõ.
- Câu hỏi ("Ai làm được không?") chưa phải cam kết.

## 5. Ví dụ
Ngày gửi: 2026-12-21 (thứ Hai), múi giờ +07:00.

**Ví dụ 1: việc được nhận**
- m1 (An): "Bình gửi báo cáo trước thứ Sáu nha"
- m2 (Bình): "Ok"
- Kết quả: positive; action "gửi báo cáo"; assignee Bình; due 2026-12-25 (không nêu giờ); status agreed; message_ids [m1, m2]

**Ví dụ 2: đổi hạn**
- Tiếp ví dụ 1, m3 (An): "Dời sang thứ Hai tuần sau nhé"
- m4 (Bình): "Được"
- Kết quả: due 2026-12-28; message_ids [m1, m2, m3, m4]

**Ví dụ 3: chỉ hỏi**
- m1 (An): "Có ai rảnh làm slide không?"
- Không ai trả lời.
- Kết quả: negative (không có việc được giao)

## 6. Quy trình gán
1. Hai người gán thử 20–30 thread, so kết quả, sửa hướng dẫn. Không đưa các thread này vào test.
2. Gán độc lập, mỗi người một file, không xem bài nhau.
3. Gán đôi toàn bộ tập test và ít nhất 20% mẫu kiểm tra.

## 7. Đo đồng thuận và xử lý bất đồng
- Cohen's Kappa: 4 nhãn và status.
- Span F1: action, citation span. `message_ids`: F1 trên tập ID.
- Tỷ lệ khớp chính xác: assignee, due.
- Mốc đề xuất: Kappa từ 0,8.
### Quy trình xử lý bất đồng
1. Hai người hoàn thành gán nhãn độc lập.
2. Đối chiếu kết quả theo từng thread và từng trường dữ liệu.
3. Ghi nhận các trường hợp khác nhau vào disagreements.csv.
4. Hai người trao đổi và đối chiếu lại bằng chứng từ message_ids.
5. Nếu vẫn không thống nhất, người thứ ba có trách nhiệm phân xử.
6. Ghi lại nhãn cuối cùng, lý do và người quyết định.
7. Không tự ý sửa kết quả gán nhãn ban đầu của hai người.

| Mã mẫu | Nhãn A | Nhãn B | Nhãn cuối | Lý do | Người quyết |
|---|---|---|---|---|---|
| | | | | | |
