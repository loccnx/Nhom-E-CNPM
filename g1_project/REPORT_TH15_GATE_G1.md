# Tóm tắt Cổng G1 - TH-15

- Phiên bản: `0.9.0-prelabel-draft` | Trạng thái: `draft`
- Tạo lúc: 2027-01-01 22:50:32 UTC
- Nguồn `DSC-AI-02`: `knkarthick/dialogsum` (https://huggingface.co/datasets/knkarthick/dialogsum) | License: `CC BY-NC-SA 4.0`
- Thread (gốc / sau lọc / bị loại): 670 / 670 / 0
- Action instances: 881 (thiếu 119 so với 1.000)
- Leakage OK: `True` | Khớp hash audit: `False`

| File | Threads | Actions | SHA-256 |
| --- | ---: | ---: | --- |
| `dsc_ai_02_unlabeled.jsonl` | - | - | `04632969637c1577cef94fe1c7a170d7c89d921a092c7688b1b99d6a9a312100` |
| `labeling_sheet_template.csv` | - | - | `4b21e516a7e9314f04b78ee63385f04e086615074b9e06a2f831b645003c87d6` |
| `dsc_ai_02_annotated.jsonl` | - | - | `missing` |
| `processed/dataset_manifest.json` | - | - | `d64925a569f114b61fdd36c8a8bd1fef40149a771eed772f82795d2eb72f9d32` |
| `processed/split_ids.json` | - | - | `8351a31d4b11dc5656e6f9eaeb634cf6ebfd676886df5e972803ff8f5cced6f4` |
| `processed/leakage_audit.md` | - | - | `324ef2901fb6c6d27e0065c6accd094b6416290c3034b9aa368b6b7eff3ae6e0` |
| `processed/dsc_ai_02_train.jsonl` | - | - | `missing` |
| `processed/dsc_ai_02_val.jsonl` | - | - | `missing` |
| `processed/dsc_ai_02_test.jsonl` | - | - | `missing` |

## DSC-AI-01
- `missing`: Chua co du lieu DSC-AI-01 trong repo; co --shared-with-dsc-ai-01 o TH-12 chi gan co.

## Còn chờ xử lý
- [ ] DSC-AI-02 co 881 actions, thieu 119 so voi moc 1.000.
- [ ] Con 1126 dong prelabel_review_needed va 0 dong trong annotator_id (TH-13).
- [ ] Chua co docs/agreement_report.md (gan kep >= 20% boi 2 nguoi).
- [ ] pilot_ids.txt dang rong.
- [ ] Chua co du lieu DSC-AI-01 (TH-11).
- [ ] SHA-256 cua processed/dataset_manifest.json lech voi leakage_audit.md.
