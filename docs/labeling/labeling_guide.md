# HƯỚNG DẪN GÁN NHÃN (TH-13)
**Phạm vi:** DSC-AI-01 và DSC-AI-02

## 1. Quy tắc chung

- Dữ liệu có thể sử dụng tiếng Việt và tiếng Anh, phải có nguồn hợp pháp và ghi rõ giấy phép (license).
- Ẩn danh thông tin nhận dạng cá nhân (PII) trước khi gán nhãn và chia tập dữ liệu.
- Chỉ sử dụng tin nhắn được tạo trước thời điểm cutoff.
- Không sử dụng tin nhắn đã bị xóa làm bằng chứng.
- Mỗi kết luận phải có `message_ids`, chỉ liệt kê những tin nhắn thực sự cần thiết để chứng minh kết luận.
- Không sử dụng mô hình AI hoặc API LLM để tạo nhãn chuẩn (ground truth) cho tập test.
- Không tự suy diễn thông tin không xuất hiện trong dữ liệu gốc.
- Khi dữ liệu không đủ căn cứ, phải sử dụng nhãn phù hợp thay vì tự phỏng đoán.

## 2. Bốn nhãn đánh giá

| Nhãn | Định nghĩa | Ví dụ |
|---|---|---|
| `positive` | Có bằng chứng rõ ràng xác nhận thông tin hoặc công việc cần trích xuất. | Bình xác nhận sẽ gửi báo cáo. |
| `negative` | Có đủ thông tin để kết luận không tồn tại thông tin hoặc công việc phù hợp tiêu chí. | An chỉ hỏi "Ai rảnh làm slide?" và không có ai nhận. |
| `unknown` | Không đủ dữ liệu để kết luận đúng hay sai. | Không xác định được người được giao nhiệm vụ. |
| `abstained` | Người gán nhãn chủ động không đưa ra kết luận do dữ liệu lỗi, mâu thuẫn nghiêm trọng hoặc không thể đánh giá theo quy tắc hiện tại. | Các tin nhắn mâu thuẫn và không xác định được quyết định cuối cùng. |

### Lưu ý

- Không sử dụng `negative` chỉ vì không tìm thấy bằng chứng.
- Không sử dụng `unknown` thay cho `abstained`.
- Mọi nhãn phải có căn cứ từ dữ liệu gốc.
- Không sử dụng kết quả AI/LLM làm ground truth cho tập test.
- `label` và `status` là hai trường khác nhau, không được sử dụng thay thế cho nhau.

## 3. DSC-AI-01: Tóm tắt có trích dẫn

Mục tiêu: Tạo bản tóm tắt ngắn gọn, chính xác và có bằng chứng từ các tin nhắn gốc.

Quy tắc:

- Mỗi ý trong bản tóm tắt phải là một khẳng định riêng.
- Mỗi khẳng định phải có `message_ids` và đoạn trích dẫn tương ứng (`citation_span`).
- Không thêm thông tin ngoài nội dung của thread.
- Nếu thread có nhiều chủ đề, phải tách từng chủ đề thành các ý riêng.
- Nếu một quyết định bị thay đổi, sử dụng quyết định mới nhất đã được xác nhận.
- Khi quyết định bị sửa, phải trích dẫn cả tin nhắn thể hiện quyết định mới.
- Không sử dụng nội dung suy đoán làm thông tin tóm tắt.

Ví dụ:

- Khẳng định: Nhóm thống nhất nộp báo cáo vào thứ Sáu.
- `message_ids`: `m1;m2`
- `citation_span`: Đoạn tin nhắn thể hiện việc thống nhất thời hạn nộp báo cáo.

## 4. DSC-AI-02: Trích xuất công việc

Mục tiêu: Xác định các công việc được đề cập trong cuộc hội thoại và trích xuất thông tin liên quan.

Mỗi công việc cần có các trường:

| Trường | Ý nghĩa | Quy tắc |
|---|---|---|
| `action` | Nội dung công việc | Ghi ngắn gọn, đúng nội dung tin nhắn. |
| `assignee` | Người thực hiện | Ghi user ID; nếu không xác định được thì ghi `unknown`. |
| `due` | Thời hạn hoàn thành | Ghi ngày hoặc thời gian theo quy tắc bên dưới; không có hạn thì `null`. |
| `status` | Trạng thái công việc | Chọn một trong bốn trạng thái quy định. |
| `message_ids` | Tin nhắn bằng chứng | Chỉ ghi ID của những tin nhắn cần thiết để chứng minh kết quả. |

### 4.1. Quy tắc thời hạn (Due)

- Nếu chỉ biết ngày nhưng không biết giờ, ghi theo định dạng `YYYY-MM-DD`.
- Nếu biết cả ngày và giờ, ghi ISO 8601 kèm múi giờ, ví dụ `2026-12-25T17:00:00+07:00`.
- Nếu không có thời hạn, ghi `null`.
- Không tự suy đoán giờ khi tin nhắn không đề cập.
- Các từ chỉ thời gian tương đối như "mai", "ngày kia", "thứ Sáu" phải được tính dựa trên thời gian và múi giờ của tin nhắn gốc.
- Nếu thời hạn được thay đổi, lấy thời hạn mới nhất đã được xác nhận.

### 4.2. Quy tắc xác định người thực hiện

- Nếu người thực hiện được nhắc tên hoặc xác định rõ qua ngữ cảnh, ghi đúng user ID.
- Không bắt buộc phải có ký hiệu `@mention` nếu ngữ cảnh đủ rõ.
- Nếu không thể xác định người thực hiện, ghi `unknown`.
- Không tự gán người thực hiện dựa trên suy đoán.

### 4.3. Quy tắc xác định trạng thái

| Status | Ý nghĩa |
|---|---|
| `proposed` | Công việc mới được đề xuất, chưa có người nhận hoặc chưa được chốt. |
| `agreed` | Công việc đã được nhận hoặc thống nhất thực hiện. |
| `cancelled` | Công việc đã bị hủy. |
| `done` | Công việc đã được xác nhận hoàn thành. |

Lưu ý:

- Câu hỏi như "Ai làm được không?" chưa được xem là cam kết thực hiện.
- Một lời đề xuất chưa có người nhận thường được gán `proposed`.
- Khi có người xác nhận nhận việc, có thể chuyển sang `agreed`.
- Chỉ chuyển sang `done` khi có bằng chứng xác nhận hoàn thành.
- Khi công việc bị hủy, trạng thái là `cancelled`.
- `label` đánh giá kết quả dữ liệu; `status` mô tả trạng thái công việc.

## 5. Ví dụ gán nhãn

**Thông tin chung:**

Ngày gửi tin nhắn: 2026-12-21 (thứ Hai).

Múi giờ: UTC+07:00.

### Ví dụ 1: Công việc được nhận

- m1 (An): "Bình gửi báo cáo trước thứ Sáu nha."
- m2 (Bình): "Ok."

Kết quả:

| Trường | Giá trị |
|---|---|
| `label` | `positive` |
| `action` | Gửi báo cáo |
| `assignee` | User ID của Bình |
| `due` | `2026-12-25` |
| `status` | `agreed` |
| `message_ids` | `m1;m2` |

Giải thích: An giao việc và Bình xác nhận nhận việc. Thứ Sáu được tính từ ngày gửi tin nhắn là 25/12/2026.

### Ví dụ 2: Thay đổi thời hạn

Tiếp tục ví dụ 1:

- m3 (An): "Dời sang thứ Hai tuần sau nhé."
- m4 (Bình): "Được."

Kết quả:

| Trường | Giá trị |
|---|---|
| `label` | `positive` |
| `action` | Gửi báo cáo |
| `assignee` | User ID của Bình |
| `due` | `2026-12-28` |
| `status` | `agreed` |
| `message_ids` | `m1;m2;m3;m4` |

Giải thích: Thời hạn mới được xác nhận là thứ Hai tuần sau, ngày 28/12/2026.

### Ví dụ 3: Chỉ hỏi, chưa có người nhận việc

- m1 (An): "Có ai rảnh làm slide không?"
- Không có ai trả lời hoặc nhận việc.

Kết quả:

| Trường | Giá trị |
|---|---|
| `label` | `negative` |
| `action` | Không có công việc được nhận |
| `assignee` | `unknown` |
| `due` | `null` |
| `status` | Không áp dụng |
| `message_ids` | `m1` |

Giải thích: Chỉ có câu hỏi, chưa có người nhận việc nên không thể kết luận có công việc được giao.

## 6. Quy trình gán nhãn

### Giai đoạn 1: Gán nhãn thử (Pilot)

1. Chọn khoảng 20–30 thread để gán nhãn thử.
2. Các thành viên thực hiện gán nhãn trên cùng bộ dữ liệu thử.
3. So sánh kết quả và ghi nhận các trường hợp khó.
4. Thảo luận, thống nhất cách hiểu và cập nhật hướng dẫn.
5. Không đưa dữ liệu pilot vào tập test chính thức.

### Giai đoạn 2: Gán nhãn chính thức

1. Hai người gán nhãn độc lập trên cùng dữ liệu được phân công.
2. Mỗi người sử dụng một file gán nhãn riêng.
3. Không xem kết quả gán nhãn của người còn lại trước khi hoàn thành.
4. Gán đôi toàn bộ tập test.
5. Gán đôi ít nhất 20% mẫu kiểm tra theo kế hoạch của nhóm.
6. Lưu lại kết quả ban đầu của từng người trước khi xử lý bất đồng.

**Lưu ý:** Giai đoạn gán nhãn độc lập sẽ được nhóm thực hiện sau khi hoàn tất việc chuẩn bị tài liệu và thống nhất quy tắc.

## 7. Đo mức độ đồng thuận

Các chỉ số dự kiến sử dụng:

| Chỉ số | Nội dung đánh giá |
|---|---|
| Cohen's Kappa | Mức độ đồng thuận đối với bốn nhãn và trạng thái công việc. |
| Span F1 | Mức độ trùng khớp giữa các đoạn văn bản `action` và `citation_span`. |
| Message IDs F1 | Mức độ trùng khớp giữa các tập `message_ids`. |
| Exact Match | Tỷ lệ khớp chính xác của `assignee` và `due`. |

Mốc đồng thuận đề xuất:

- Cohen's Kappa đạt từ 0,8 trở lên.
- Các trường hợp bất đồng phải được ghi nhận và xử lý.
- Không tự ý thay đổi kết quả ban đầu để làm tăng chỉ số đồng thuận.

## 8. Quy trình xử lý bất đồng

1. Hai người hoàn thành gán nhãn độc lập.
2. Đối chiếu kết quả theo từng thread và từng trường dữ liệu.
3. Ghi nhận các trường hợp khác nhau vào `disagreements.csv`.
4. Hai người trao đổi và đối chiếu lại bằng chứng từ `message_ids`.
5. Nếu vẫn không thống nhất, người thứ ba có trách nhiệm phân xử.
6. Ghi lại nhãn cuối cùng, lý do và người quyết định.
7. Không tự ý sửa kết quả gán nhãn ban đầu của hai người.
8. Lưu kết quả phân xử riêng để phục vụ kiểm tra và đánh giá.

Mẫu ghi nhận bất đồng:

| Mã mẫu | Nhãn A | Nhãn B | Nhãn cuối | Lý do | Người quyết |
|---|---|---|---|---|---|
| | | | | | |

## 9. Lưu trữ và quản lý dữ liệu

- Lưu hướng dẫn gán nhãn trong `docs/labeling/labeling_guide.md`.
- Lưu template gán nhãn trong thư mục `docs/labeling/`.
- Mỗi người gán nhãn sử dụng file riêng.
- Lưu các trường hợp bất đồng trong `disagreements.csv`.
- Không ghi đè kết quả gán nhãn ban đầu.
- Các thay đổi trong hướng dẫn phải được nhóm thống nhất trước khi áp dụng chính thức.
- Mọi dữ liệu gán nhãn phải có thể truy xuất về tin nhắn nguồn.

---

**Trạng thái tài liệu:** Bản nháp chờ nhóm duyệt.

**Công việc còn lại:** Thống nhất hướng dẫn, chuẩn bị template và thực hiện gán nhãn độc lập, kiểm tra đồng thuận ở giai đoạn tiếp theo.
