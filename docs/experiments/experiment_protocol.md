 - protocol_id: EXP-01
 - status: DRAFT
 - jira_issue: TH-9
 - epic: TH-2
 - owner: Vỹ Phạm Triệu
 - approved_by: (chờ duyệt)
 - approved_date: (chờ duyệt)
 - commit_sha: (cập nhật sau commit mới)
 - sha256: (cập nhật sau khi tạo SHA256)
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
- Hardware & time budget (G0 planning, chưa chạy train):
  + GPU: Chưa chốt, chờ Leader xác nhận tài nguyên được cấp.
  + VRAM: Chưa chốt, cần xác nhận theo backbone được lựa chọn (Qwen 2.5 3B/7B LoRA).
  + RAM: Chưa chốt, chờ xác nhận cấu hình máy chạy thí nghiệm.
  + Storage: Cần đủ dung lượng lưu dataset đã xử lý, model checkpoint và experiment logs.
  + Estimated runtime: Chưa chốt, sẽ ước lượng sau khi xác nhận phần cứng và cấu hình thí nghiệm.
  + Fallback: Ưu tiên backbone nhỏ hơn hoặc giảm batch size, max_tokens và sử dụng gradient accumulation nếu tài nguyên hạn chế.
  + Budget approval: Chờ Leader xác nhận trước khi bắt đầu training.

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

#4. Ngưỡng chỉ số (DoD) & Nhật ký khóa file

## DSC-AI-01: Grounded Generation
- Factual claims có nguồn hỗ trợ >= 95%.
- Ca thiếu nguồn được abstain đúng >= 90%.
- Input answerable được trả lời đủ ý >= 80%.
- Cải thiện so với baseline mạnh nhất >= 5 điểm %.
**Citation & Hallucination Metrics:**
- Citation Precision >= 0.95.
- Citation Recall >= 0.90.
- Hallucination Rate <= 0.05.
### DSC-AI-02: Action Extraction
- Action Span F1 >= 0.80.
- Owner EM >= 0.80.
- Due-date EM >= 0.80.
- False task trên trường hợp no-action <= 5%.
- Cải thiện so với baseline mạnh nhất >= 5 điểm %.
- Timezone Accuracy >= 0.95.
### Metric Evaluation
- Citation Precision: tỷ lệ citation hỗ trợ chính xác cho factual claims.
- Citation Recall: tỷ lệ factual claims có nguồn hỗ trợ được trích dẫn đầy đủ.
- Hallucination Rate: tỷ lệ factual claims không được hỗ trợ bởi nguồn dữ liệu.
- Timezone Accuracy: tỷ lệ deadline được chuẩn hóa đúng timezone theo ground truth.
- Các metric được đánh giá trên tập test độc lập, không sử dụng tập test trong quá trình tuning hoặc training.
- Các ngưỡng metric là mục tiêu đề xuất, chờ Leader xác nhận.
## lock_info
lock_info:
  status: DRAFT
  approved_by: (chờ duyệt)
  approved_date: (chờ duyệt)
  commit_sha: (cập nhật sau commit mới)
  sha256: (cập nhật sau khi tạo SHA256)
