
# Label Template

Bảng rút gọn dùng để xem và gán nhãn dữ liệu.

| thread_id | timezone | allowed_members | messages_preview | label | is_no_action | action_id | action_details | owner_id | review_info |
|---|---|---|---|---|---|---|---|---|---|
| T001 | Ho_Chi_Minh | An (101), Bình (102) | An yêu cầu Bình gửi báo cáo trước 17:00 ngày 25/12. Bình đồng ý. | positive | false | A001 | Gửi báo cáo; Evidence: 1001, 1002 | 102 | Due: 2026-12-25T10:00:00Z; Status: agreed |
| T002 | Ho_Chi_Minh | An (101) | An hỏi có ai rảnh làm slide không. | negative | true | — | — | — | Hard case: question_not_commitment |

## Giải thích các cột

- thread_id: Mã cuộc hội thoại.
- timezone: Múi giờ.
- allowed_members: Danh sách thành viên.
- messages_preview: Nội dung tin nhắn.
- label: Nhãn phân loại.
- is_no_action: Có hay không có hành động.
- action_id: Mã hành động.
- action_details: Nội dung hành động và tin nhắn bằng chứng.
- owner_id: Người chịu trách nhiệm.
- review_info: Hạn hoàn thành và trạng thái.
