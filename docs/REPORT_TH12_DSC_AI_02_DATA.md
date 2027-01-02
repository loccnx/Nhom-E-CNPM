# BÁO CÁO KẾT QUẢ THỰC HIỆN TASK TH-12 (`[G1-02]`)
## Thu thập & Chuẩn hóa Dữ liệu Nguồn cho Chức năng AI `DSC-AI-02` (Trích Hành động, Người nhận & Thời hạn từ Hội thoại)

| Thuộc tính | Thông tin chi tiết |
| --- | --- |
| **Dự án / Phân hệ** | Odoo 19.0 / Discuss (`custom_addons/erp_discuss_student`) |
| **Jira Epic / Task** | Epic [TH-3](https://chithanhchemistry.atlassian.net/browse/TH-3) (`[G1]`) → Task **[TH-12](https://chithanhchemistry.atlassian.net/browse/TH-12)** (`[G1-02]`) |
| **Truy vết đề bài** | `DSC-FR-07` → `DSC-MF-07` → `DSC-AC-07` · `DSC-AI-02-RQ-01`, `RQ-03`, `RQ-05` · `DATA-01..04` |
| **Đích nghiệp vụ Odoo (chốt G0)** | Chuyển đổi `Action Draft` sau khi người dùng xác nhận sang **`mail.activity`** |
| **Ngày cập nhật** | 29/12/2026 |
| **Trạng thái hiện tại** | **Hoàn tất chuẩn hóa 670 threads & tiền gán nhãn khớp 100% pipeline `g1_project/` (0 lỗi kiểm định & gộp JSONL thành công 670/670 threads)** — *Đang mở 2 hạng mục trước khi đóng Cổng G1: bổ sung ~119 action instances để vượt sàn `≥ 1.000` và hoàn tất human review + gán nhãn kép (`TH-13`).* |

---

## 1. Mục tiêu & Phạm vi Truy vết của Task `TH-12`

Task **`TH-12` (`[G1-02]`)** chịu trách nhiệm xây dựng tập dữ liệu nguồn đã chuẩn hóa sang schema hội thoại ERP cho bài toán **`DSC-AI-02` — Trích hành động, người nhận và thời hạn từ hội thoại** (*Action Extraction*).

Theo `Odoo/Discuss/REQUIREMENTS.md` (Mục 13.2) và `Odoo/AI_REQUIREMENTS_STANDARD.md` (Mục 3), dữ liệu đầu ra của `TH-12` phải thỏa mãn các yêu cầu cốt lõi sau:

1. **`DSC-AI-02-RQ-01` (Dữ liệu và nhãn):**
   - **Input:** Thread văn bản dạng chuỗi tin nhắn có `[message_id]`, `author_id`, `timestamp` UTC, `timezone` ngữ cảnh, và danh sách thành viên được phép (`allowed_members_json`).
   - **Target:** Phân loại nhãn (`label`: `positive`/`negative`/`unknown`/`abstained`), span hành động (`span_text`), bằng chứng tin nhắn (`evidence_message_ids`), người chịu trách nhiệm (`owner_id` hoặc `unknown`), thời hạn quy đổi về UTC (`due_at_utc` hoặc rỗng), và phân biệt rạch ròi **4 trạng thái**: `proposed`, `agreed`, `cancelled`, `done`.
2. **`DSC-AI-02-RQ-03` & `DATA-04` (Quy mô sàn):**
   - Tối thiểu **500 threads** và **≥ 1.000 action instances** đã gán nhãn; đảm bảo đủ nguồn cho tập test **≥ 100 threads** (bao gồm cả `no-action threads`, việc đổi deadline và việc đã hủy).
3. **`DSC-AI-02-RQ-05` (Độ khó bắt buộc):**
   - Bao phủ đủ **5 nhóm ca khó**: `relative_date_tz` (ngày tương đối theo múi giờ), `owner_without_mention` (giao người không được `@mention`), `deadline_changed` (đổi thời hạn), `cancelled_action` (việc đã hủy), `question_not_commitment` (câu hỏi chưa phải cam kết) — và có mẫu **tổ hợp ≥ 2 ca khó xuất hiện đồng thời** trong cùng một hành động/thread.

---

## 2. Nguồn Dữ liệu, License, An toàn PII & Chính sách Dùng chung (`DATA-01`)

| Hạng mục | Chi tiết áp dụng cho `DSC-AI-02` |
| --- | --- |
| **Nguồn dữ liệu nền** | Tập hội thoại công khai **DialogSum** (`knkarthick/dialogsum` trên Hugging Face), được chuyển đổi sang cấu trúc thread ERP bằng `g1_project/convert_dialogsum_to_dsc_ai_02.py`. |
| **Giấy phép (License)** | **CC BY-NC-SA 4.0** (nguồn học thuật công khai hợp pháp, phù hợp mục đích đồ án sinh viên theo `docs/experiments/experiment_protocol.md`). |
| **Đơn vị mẫu & Mức nhóm (Group Key)** | `thread_id` (`THR-0001` → `THR-0670`). Toàn bộ tin nhắn và nhiều action phát sinh trong cùng một cuộc hội thoại mang chung `thread_id` để phục vụ Group Split 70/15/15 chống rò rỉ tại `TH-14` (`g1_project/split_audit_g1_04.py`). |
| **Loại bỏ PII** | 100% tài khoản người dùng đã được ẩn danh hóa thành mã giả định (`u101`/`Person1`, `u102`/`Person2`...). Kiểm tra tự động bằng regex trên toàn bộ `1.126` dòng xác nhận **`0` địa chỉ email / dữ liệu khách hàng thực**. |
| **Công bố dùng chung với `DSC-AI-01`** | *Ghi nhận minh bạch (`DATA-04`):* Nếu `DSC-AI-01` (`TH-11`) sử dụng một phần hội thoại từ cùng kho DialogSum, hai task vẫn duy trì file nhãn, schema target, split và báo cáo đánh giá độc lập; phần giao thoa nguồn được đánh dấu qua trường `shared_with_dsc_ai_01` và công bố rõ trong `dataset_manifest.json` tại `TH-15`, không cộng dồn để che thiếu mẫu. |

---

## 3. Đặc tả Schema 15 Cột Chuẩn hóa & Ánh xạ sang Odoo 19.0

Bộ dữ liệu tại [g1_project/data/dsc_ai_02/labeling_sheet_template.csv](../g1_project/data/dsc_ai_02/labeling_sheet_template.csv) tuân thủ đúng **15 cột** theo `g1_project/labeling_guide.md` và tương thích trực tiếp với `g1_project/convert_dialogsum_to_dsc_ai_02.py`:

| STT | Tên cột | Vai trò | Kiểu dữ liệu / Miền giá trị | Ánh xạ sang Odoo 19.0 (`erp_discuss_student`) |
| --- | --- | --- | --- | --- |
| 1 | `thread_id` | Nguồn (khóa nhóm) | Chuỗi `THR-0001`..`THR-0670` | `discuss.channel.id` / snapshot thread ID |
| 2 | `timezone` | Nguồn | IANA timezone (`UTC`, `Asia/Ho_Chi_Minh`, `Asia/Tokyo`, `Europe/London`) | `res.users.tz` tại thời điểm `cutoff` |
| 3 | `allowed_members_json` | Nguồn | JSON mảng `[{"user_id": int, "name": str}, ...]` | Thành viên hợp lệ (`discuss.channel.member`) |
| 4 | `messages_preview` | Nguồn | Chuỗi hội thoại `[msg_id] u<id> (<UTC>): <body> \| ...` | `mail.message` (id, author_id, date, body) |
| 5 | `label` | Nhãn cấp dòng | `positive` / `negative` / `unknown` / `abstained` | Phân loại quyết định hành động |
| 6 | `is_no_action` | Nhãn nhị phân | `true` (`negative`) / `false` (`positive`) | Quyết định có tạo `erp.discuss.action.draft` hay không |
| 7 | `action_id` | Định danh | `ACT-XXXX-1`, `ACT-XXXX-2`, ... | Khóa duy nhất của từng đề nghị hành động |
| 8 | `span_text` | Nhãn Target | Mô tả hành động cần làm (để trống nếu `negative`) | `mail.activity.summary` / `note` |
| 9 | `evidence_message_ids` | Nhãn Giải thích | Danh sách ID tin nhắn ngăn bởi `;` (vd: `10004;10005`), khớp `[ID]` | Bằng chứng trích dẫn (`evidence_message_ids` M2M) |
| 10 | `owner_id` | Nhãn Target | `user_id` trong `allowed_members_json` hoặc `unknown` | `mail.activity.user_id` (chặn gán người ngoài kênh) |
| 11 | `due_at_utc` | Nhãn Target | ISO-8601 UTC `YYYY-MM-DDTHH:MM:SSZ` hoặc rỗng | `mail.activity.date_deadline` (đã quy đổi timezone) |
| 12 | `status` | Nhãn Target | Đúng 1 trong 4 giá trị: `proposed`, `agreed`, `cancelled`, `done` | Phân loại cam kết (không tạo task cho `cancelled`/`done`) |
| 13 | `hard_cases` | Phân slice đánh giá | Tập con: `relative_date_tz`, `owner_without_mention`, `deadline_changed`, `cancelled_action`, `question_not_commitment` | Phục vụ đánh giá slice metric tại `TH-21` (`EXP-04`) |
| 14 | `annotator_id` | Truy vết `DATA-02` | Hiện tại: `prelabel_review_needed`; sau review đổi thành mã người soát (`ann_<tên>`) | Bằng chứng nguồn gốc nhãn trong `dataset_manifest.json` |
| 15 | `notes` | Ghi chú | Hướng dẫn bổ sung / ghi chú xử lý bất đồng | Biên bản giải quyết conflict |

---

## 4. Thống kê Định lượng Bộ Dữ liệu Hiện tại

Toàn bộ thống kê dưới đây được trích xuất tự động trực tiếp bằng [g1_project/validate_dsc_ai_02.py](../g1_project/validate_dsc_ai_02.py):

### 4.1. Bảng Tổng quan Quy mô

| Chỉ số | Giá trị đo được | Tỷ lệ / Ghi chú |
| --- | --- | --- |
| **Tổng số dòng dữ liệu (không tính header)** | **1.126 dòng** | Tổng 1.127 dòng gồm tiêu đề |
| **Tổng số thread độc lập (`thread_id`)** | **670 threads** | **Đạt sàn `≥ 500 threads`** (+34%) |
| **Số thread có hành động (`label = positive`)** | **425 threads** | 63,43% tổng số thread |
| **Số thread không có hành động (`label = negative`)** | **245 threads** | 36,57% tổng số thread (đủ phong phú để đánh giá *False task ≤ 5%*) |
| **Tổng số Action Instances gán nhãn** | **881 actions** | Trung bình **2,07 actions / action-thread**; **còn thiếu 119 actions so với sàn 1.000** |
| **Số thread có nhiều hành động (≥ 2 actions/thread)** | **265 threads** | 62,35% trong nhóm action-threads (tối đa **8 actions/thread**) |
| **Action xác định rõ người nhận (`owner_id` ≠ `unknown`)** | **742 actions** | 84,22% tổng số actions |
| **Action không rõ người nhận (`owner_id = unknown`)** | **139 actions** | 15,78% tổng số actions |
| **Action có thời hạn cụ thể (`due_at_utc` ≠ rỗng)** | **215 actions** | 24,40% tổng số actions (đã chuẩn hóa ISO-8601 UTC) |
| **Action không có hạn cụ thể (`due_at_utc` rỗng)** | **666 actions** | 75,60% tổng số actions |

### 4.2. Phân bố 4 Trạng thái Hành động (`status` trên 881 actions)

| Trạng thái (`status`) | Số lượng | Tỷ trọng | Ý nghĩa nghiệp vụ trong `DSC-AI-02` |
| --- | ---: | ---: | --- |
| `agreed` | **527** | 59,82% | Người nhận đã xác nhận/cam kết thực hiện — ứng viên chính tạo `mail.activity`. |
| `proposed` | **164** | 18,62% | Mới đề xuất/nhờ vả, chưa có xác nhận dứt khoát — cần cảnh báo người duyệt. |
| `done` | **138** | 15,66% | Hành động đã thực hiện xong ngay trong hội thoại — tránh tạo nhắc việc thừa. |
| `cancelled` | **52** | 5,90% | Hành động đã bị hủy bỏ ở tin nhắn sau — bắt buộc loại trừ khi sinh task. |
| **Tổng cộng** | **881** | **100,00%** | **Đủ 4/4 trạng thái theo `DSC-AI-02-RQ-01`** |

```mermaid
xychart-beta
    title "Phan bo 4 trang thai hanh dong (status) tren 881 action instances"
    x-axis ["agreed", "proposed", "done", "cancelled"]
    y-axis "So luong action" 0 --> 560
    bar [527, 164, 138, 52]
```

### 4.3. Phân bố 5 Nhóm Ca khó & Tổ hợp Ca khó (`DSC-AI-02-RQ-05`)

| Mã ca khó (`hard_cases`) | Số lượt xuất hiện | Vai trò kiểm thử độ khó |
| --- | ---: | --- |
| `relative_date_tz` | **212** | Quy đổi ngày tương đối (*tomorrow, next Friday, in two weeks...*) theo đúng `timezone` về UTC. |
| `owner_without_mention` | **192** | Giao việc theo ngữ cảnh hội thoại không có `@mention` tường minh. |
| `cancelled_action` | **52** | Việc đã đề cập/thống nhất nhưng bị hủy ở tin nhắn sau đó. |
| `question_not_commitment` | **46** | Câu hỏi thăm/gợi ý không phải cam kết hành động (chống tạo task giả). |
| `deadline_changed` | **20** | Thời hạn được sửa đổi ở các lượt trao đổi sau (model phải lấy mốc cuối). |
| **Tổ hợp ≥ 2 ca khó đồng thời** | **79 dòng** (trên **64 threads**) | Đáp ứng yêu cầu bắt buộc xử lý ≥ 2 điều kiện khó cùng xuất hiện (`DSC-AI-02-RQ-05`). |

```mermaid
xychart-beta
    title "Phan bo 5 nhom ca kho (hard_cases) va to hop >= 2 ca kho"
    x-axis ["relative_date_tz", "owner_no_mention", "cancelled_action", "question_not_comm", "deadline_changed", "Combo>=2"]
    y-axis "So luong dong" 0 --> 230
    bar [212, 192, 52, 46, 20, 79]
```

### 4.4. Phân bố Múi giờ (`timezone` trên 670 threads)

| Múi giờ (`timezone`) | Offset tiêu chuẩn | Số threads | Tỷ trọng |
| --- | --- | ---: | ---: |
| `UTC` | `+00:00` | **168** | 25,07% |
| `Asia/Ho_Chi_Minh` | `+07:00` | **168** | 25,07% |
| `Asia/Tokyo` | `+09:00` | **167** | 24,93% |
| `Europe/London` | `+00:00` / `+01:00` (BST) | **167** | 24,93% |
| **Tổng cộng** | — | **670** | **100,00%** |

---

## 5. Minh họa Mẫu Thực tế Trích trực tiếp từ Bộ Dữ liệu

| `thread_id` | `action_id` | `timezone` | `label` | `span_text` | `evidence_message_ids` | `owner_id` | `due_at_utc` | `status` | `hard_cases` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `THR-0001` | `ACT-0001-1` | `Asia/Ho_Chi_Minh` | `positive` | *Come in for a medical check-up at least once a year* | `10004;10005` | `102` | *(rỗng)* | `agreed` | *(rỗng)* |
| `THR-0002` | `ACT-0002-2` | `UTC` | `positive` | *Administer Rubella and Mumps vaccines to Ricky in two weeks* | `10015;10016;10017` | `101` | `2026-10-15T10:12:00Z` | `agreed` | `relative_date_tz` |
| `THR-0006` | `ACT-0006-2` | `UTC` | `positive` | *Introduce some friends to Lisa* | `10052` | `102` | *(rỗng)* | `proposed` | *(rỗng)* |
| `THR-0003` | `ACT-0003-1` | `Asia/Tokyo` | `positive` | *Help look for and find the missing set of five keys* | `10019;10021;10023;10024;10026` | `102` | *(rỗng)* | `done` | *(rỗng)* |
| `THR-0030` | `ACT-0030-1` | `UTC` | `positive` | *Clean the house today* | `10260;10261;10262;10263` | `unknown` | `2026-10-06T23:59:59Z` | `cancelled` | `cancelled_action,relative_date_tz` |
| `THR-0036` | `ACT-0036-1` | `Europe/London` | `positive` | *Go to the cinema on Friday instead of tonight* | `10323;10324;10341` | `unknown` | `2026-10-09T22:59:59Z` | `proposed` | `relative_date_tz,deadline_changed` |
| `THR-0045` | `ACT-0045-1` | `Asia/Ho_Chi_Minh` | `negative` | *(rỗng)* | *(rỗng)* | *(rỗng)* | *(rỗng)* | *(rỗng)* | `question_not_commitment` |

---

## 6. Kết quả Kiểm định Kỹ thuật & Kiểm thử Tương thích Pipeline

### 6.1. Kiểm toán Toàn vẹn Tự động (`g1_project/validate_dsc_ai_02.py`)
Cách tái lập trên Terminal:
```powershell
cd g1_project
python validate_dsc_ai_02.py
```

| Hạng mục kiểm định | Số lỗi phát hiện | Kết quả |
| --- | ---: | --- |
| Mọi `evidence_message_ids` đều tồn tại hợp lệ trong `[ID]` của `messages_preview` | **0** | Đạt |
| Mọi `owner_id` thuộc danh sách `allowed_members_json` hoặc bằng `unknown` | **0** | Đạt |
| Định dạng `due_at_utc` chuẩn ISO-8601 UTC (`^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$`) | **0** | Đạt |
| Miền giá trị `status` nằm trong `{proposed, agreed, cancelled, done}` | **0** | Đạt |
| Miền giá trị `hard_cases` thuộc đúng 5 mã quy ước | **0** | Đạt |
| Phát hiện rò rỉ email PII trong `messages_preview` | **0** | Đạt |
| `label` & `is_no_action` hợp lệ và nhất quán theo từng `thread_id` | **0** | Đạt |
| `action_id` duy nhất & `span_text` đầy đủ cho mọi dòng `positive` | **0** | Đạt |

### 6.2. Kiểm thử Tương thích Pipeline Gộp của Nhóm (`convert_dialogsum_to_dsc_ai_02.py`)
Đã chạy thử lệnh gộp trực tiếp trên bộ dữ liệu:
```powershell
python convert_dialogsum_to_dsc_ai_02.py --merge-csv data/dsc_ai_02/labeling_sheet_template.csv --base-jsonl data/dsc_ai_02/dsc_ai_02_unlabeled.jsonl --output-jsonl data/dsc_ai_02/dsc_ai_02_annotated.jsonl
```
- **Kết quả:** `Da gop 670 thread ...; bo qua 0 thread chua gan` (**0 lỗi**).
- Đã chuyển dấu phân cách `evidence_message_ids` sang dấu chấm phẩy `;` đúng chuẩn `g1_project/labeling_guide.md` để tránh triệt để lỗi Google Sheets / Excel vùng `vi_VN` tự ép số thập phân.

### 6.3. Định danh Tệp & Checksum Tạm thời (Bản Pre-label v0.9)
- **Đường dẫn trong repo:** `g1_project/data/dsc_ai_02/labeling_sheet_template.csv`
- **Kích thước tệp:** `1.512.292` bytes (~1,44 MB)
- **SHA-256 (bản tiền gán nhãn hiện tại):** `4B21E516A7E9314F04B78EE63385F04E086615074B9E06A2F831B645003C87D6`

---

## 7. Đối chiếu Tiêu chí Hoàn thành (DoD / AC của `TH-12`) & Điểm Còn Mở

| Tiêu chí DoD / AC (`TH-12` trên Jira) | Hiện trạng thực tế | Đánh giá |
| --- | --- | --- |
| Quy mô `≥ 500 threads` | **670 threads** (245 no-action threads → đủ nguồn cho ≥ 100 test threads gồm no-action) | **Đạt** |
| Quy mô `≥ 1.000 action instances` gán nhãn | Hiện có **881 action instances** (còn thiếu **119 actions**) | **Cần bổ sung** |
| Phân biệt rõ 4 trạng thái (`proposed`, `agreed`, `cancelled`, `done`) | Đủ 4 trạng thái (`527 / 164 / 138 / 52`), 0 lỗi giá trị | **Đạt** |
| Bao phủ đủ 5 nhóm ca khó và tổ hợp `≥ 2` ca khó | Đủ 5/5 nhóm (`212 / 192 / 52 / 46 / 20`) và **79 dòng tổ hợp ≥ 2 ca khó** (64 threads) | **Đạt** |
| Tính độc lập nhãn người (`DATA-02`, chuyển giao sang `TH-13`) | 100% dòng hiện gắn cờ `annotator_id = prelabel_review_needed` (nhãn nháp, **chưa coi là Gold Test Set**) | **Chuyển tiếp `TH-13`** |

### Kế hoạch hành động tiếp theo để đóng trọn Cổng G1 (`TH-12` → `TH-15`)
1. **Đóng khoảng trống 119 action instances (`TH-12`):** Bổ sung ~70–90 threads hội thoại ERP/Discuss (hoặc xin Leader/Giảng viên duyệt ngoại lệ quy mô bằng văn bản theo `DATA-04` trước khi train).
2. **Hoàn tất review con người & gán nhãn kép (`TH-13` — `DATA-02`):** Chia đoạn `thread_id` để thành viên soát theo `g1_project/labeling_guide.md`, đổi `annotator_id` sang mã cá nhân, ghi các mã pilot vào `g1_project/pilot_ids.txt`, và thực hiện gán kép độc lập 2 người trên ≥ 20% mẫu kiểm tra để tính Cohen's Kappa / Span F1.
3. **Group Split & Khóa Manifest (`TH-14` & `TH-15`):** Chạy `g1_project/2_gop_va_chia.bat` (hoặc `split_audit_g1_04.py`) sau khi review xong để xuất `split_ids.json`, `dataset_manifest.json` và `leakage_audit.md`.

---

## 8. Danh mục Bằng chứng & Xác nhận Phê duyệt

- **Jira Ticket:** https://chithanhchemistry.atlassian.net/browse/TH-12
- **Google Sheets gán nhãn:** https://docs.google.com/spreadsheets/d/11PxmUfbhfNjeuNCF-zU30TxWpa4WXWGC9_KBAzKDfVE/edit?gid=1480227193#gid=1480227193
- **Dữ liệu chuẩn hóa:** [g1_project/data/dsc_ai_02/labeling_sheet_template.csv](../g1_project/data/dsc_ai_02/labeling_sheet_template.csv)
- **Script kiểm định tự động:** [g1_project/validate_dsc_ai_02.py](../g1_project/validate_dsc_ai_02.py)

### Xác nhận rà soát Task `TH-12`
- **Người thực hiện (`R3 — AI/Data DSC-AI-02`):** Dao Chi Thanh · Ngày: 29/12/2026
- **Leader kiểm tra (`R1`):** `[ ] Đồng ý phương án bổ sung ≥ 119 actions` · `[ ] Đạt tiêu chuẩn chuyển sang TH-13`
