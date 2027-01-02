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
| Nhãn | Khi nào dùng |
|---|---|
| positive | Đủ bằng chứng là đúng / có việc |
| negative | Có bằng chứng là không (nói đùa, phủ định, chỉ hỏi) |
| unknown | Người gán không đủ dữ liệu để kết luận |
| abstained | Nguồn thiếu hoặc mâu thuẫn, hệ thống nên từ chối trả lời |

## 3. DSC-AI-01: tóm tắt có trích dẫn
- Mỗi ý là một khẳng định, kèm `message_ids` và đoạn trích dẫn (citation span).
- Không thêm thông tin ngoài thread.
- Trộn nhiều chủ đề: tách mỗi chủ đề thành ý riêng.
- Quyết định bị sửa: lấy quyết định mới nhất, trích cả tin sửa.
- Thành viên mất quyền: **nhóm cần chốt** có được dùng tin của họ không.

## 4. DSC-AI-02: trích việc
Gán trên `labeling_sheet_template.csv` (không dùng `label_template.csv`). Một thread có nhiều việc thì thêm dòng, giữ nguyên `thread_id`.

| Cột | Cách ghi |
|---|---|
| `label` | positive / negative / unknown / abstained (xem mục 2). Việc đã hủy hoặc đã xong vẫn là positive |
| `span_text` | đoạn văn bản mô tả việc; chỉ điền khi positive |
| `owner_id` | user ID dạng số (ví dụ `102`); chưa rõ thì `unknown` |
| `due_at_utc` | giờ UTC, ví dụ `2026-12-25T10:00:00Z`; không có hạn thì để trống |
| `status` | xem bảng dưới; chỉ điền khi positive |
| `evidence_message_ids` | mã tin dạng số, ngăn bằng `;` (ví dụ `10000;10001`) |
| `hard_cases` | `relative_date_tz`, `owner_without_mention`, `deadline_changed`, `cancelled_action`, `question_not_commitment` |

**Nhóm cần chốt:** hạn không nêu giờ (hoặc "cuối ngày") thì ghi mấy giờ.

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

Trong CSV, tên người và `m1`, `m2` ở các ví dụ được thay bằng user ID và mã tin dạng số.

## 6. Quy trình gán
1. Hai người gán thử 20–30 thread, so kết quả, sửa hướng dẫn. Không đưa các thread này vào test: ghi mã của chúng vào `pilot_ids.txt`.
2. Gán độc lập, mỗi người một file, không xem bài nhau.
3. Gán đôi toàn bộ tập test và ít nhất 20% mẫu kiểm tra.

## 7. Đo đồng thuận và xử lý bất đồng
- Cohen's Kappa: 4 nhãn và status.
- Span F1: action, citation span. `message_ids`: F1 trên tập ID.
- Tỷ lệ khớp chính xác: assignee, due.
- Mốc đề xuất: Kappa từ 0,8.

| Mã mẫu | Nhãn A | Nhãn B | Nhãn cuối | Lý do | Người quyết |
|---|---|---|---|---|---|
| | | | | | |
