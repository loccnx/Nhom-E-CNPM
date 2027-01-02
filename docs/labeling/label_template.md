
# Label Template

Bảng mẫu đầy đủ 15 cột dùng để gán nhãn dữ liệu TH13.

| thread_id | timezone | allowed_members_json | messages_preview | label | is_no_action | action_id | span_text | evidence_message_ids | owner_id | due_at_utc | status | hard_cases | annotator_id | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T001 | Ho_Chi_Minh | [101,102] | An yêu cầu Bình gửi báo cáo trước 17:00 ngày 25/12. Bình đồng ý. | positive | false | A001 | Gửi báo cáo | [1001,1002] | 102 | 2026-12-25T10:00:00Z | agreed | — | annotator_01 | Bình xác nhận nhận việc |
| T002 | Ho_Chi_Minh | [101] | An hỏi có ai rảnh làm slide không. | negative | true | — | — | [] | — | — | — | question_not_commitment | annotator_01 | Chỉ hỏi, chưa có người nhận việc |

## Giải thích các cột

1. `thread_id`: Mã cuộc hội thoại.
2. `timezone`: Múi giờ.
3. `allowed_members_json`: Danh sách thành viên được phép tham gia.
4. `messages_preview`: Nội dung tin nhắn.
5. `label`: Nhãn phân loại.
6. `is_no_action`: Có hay không có hành động.
7. `action_id`: Mã hành động.
8. `span_text`: Nội dung hành động được trích xuất.
9. `evidence_message_ids`: ID tin nhắn làm bằng chứng.
10. `owner_id`: ID người chịu trách nhiệm.
11. `due_at_utc`: Hạn hoàn thành theo UTC.
12. `status`: Trạng thái hành động.
13. `hard_cases`: Trường hợp khó khi gán nhãn.
14. `annotator_id`: ID người gán nhãn.
15. `notes`: Ghi chú bổ sung.
