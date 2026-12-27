 - protocol_id: EXP-01
 - status: locked
 - jira_issue: TH-9
 - epic: TH-2
 - owner: Vỹ Phạm Triệu
 - approved_by: Thanh Chi
 - approved_date: 2026-12-23
 - commit_sha: 9ccdcf2d24b8d8d36bcc457637d9cd0dfe06d480
 - sha256: PENDING_SHA256
 - scope: G0 specification only (no training or benchmarking in TH Sprint 1)
 - seeds: [42, 1024, 2026]

Giao thức thử nghiệm EXP-01

#1. tính khả thi (VN/EN)
- DSC-AI-01 (Grounded generation / Thread summary có trích dẫn): nguồn VN/EN hợp pháp (ghi rõ license, không vi phạm PII/bản quyền), mục tiêu >= 500 cặp thread-summary có trích dẫn.
- DSC-AI-02 (Action extraction): nguồn VN/EN hợp pháp (ghi rõ license, không vi phạm PII/bản quyền), mục tiêu >= 500 threads, >= 1.000 action instances.
- Cutoff & anti-leakage: lọc theo mốc thời gian/message cutoff, ẩn danh PII trước khi chia split (đồng bộ G1).

#2. mô hình và phần cứng
- DSC-AI-01 backbone (local): Qwen 2.5 3B/7B LoRA (dự kiến, chạy offline/local).
- DSC-AI-02 backbone (local): DeBERTa / XLM-R hoặc structured decoder local (dự kiến).
- Hardware & time budget (ước lượng G0, chưa chạy train): GPU/VRAM dự kiến (điền cấu hình máy/thuê), RAM/disk đủ chứa checkpoint, giới hạn giờ/chi phí thuê do Leader chốt.

#3. khóa giao thức
- mục tiêu và đầu vào:
+ DSC-AI-01: summary + citation spans (đúng ngữ cảnh, chống leakage).
+ DSC-AI-02: action span/tuple, assignee, deadline + chuẩn hóa timezone.
- đôi chiếu (2/task — đặc tả):
+ DSC-AI-01: B1 = Extractive Lead/Last; B2 = Frozen Backbone.
+ DSC-AI-02: B1 = Rule Mention/Date Parser; B2 = Frozen Structured Model.
- thử nghiệm loại bỏ (2/task — đặc tả):
+ DSC-AI-01: A1 = bỏ chunking/citation guard; A2 = bỏ LoRA/prompt constraint.
+ DSC-AI-02: A1 = bỏ timezone normalizer; A2 = bỏ context window.
- Hyperparameter search space (dải dự kiến): lr [1e-5, 5e-4], lora_r/alpha [8/16, 16/32, 32/64], batch_size [1, 2, 4, 8], grad_accum [1, 4, 8], epochs [1, 5], max_tokens [512, 2048].

#4. ngưỡng chỉ số (DoD) & Nhật ký khóa file
- DSC-AI-01: ngưỡng citation/grounding (precision/recall, tỷ lệ hallucination) & chất lượng tóm tắt — chờ Thanh Chi duyệt trước train.
- DSC-AI-02: ngưỡng F1/exact match (action span, assignee, deadline) & độ chính xác chuẩn hóa timezone — chờ Thanh Chi duyệt trước train.
- Lock info (điền sau khi duyệt):
- `approved_by`: Thanh Chi
  - `approved_date`: 2026-12-23
  - `commit_sha`: `9ccdcf2d24b8d8d36bcc457637d9cd0dfe06d480`
  - `sha256`: `PENDING_SHA256`
