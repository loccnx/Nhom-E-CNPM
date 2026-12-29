# Tóm tắt Cổng G1 - TH-15

- Phiên bản: `0.9.0-prelabel-draft` | Trạng thái: `draft`
- Tạo lúc: 2026-12-29 12:58:02 UTC
- Nguồn `DSC-AI-02`: `knkarthick/dialogsum` (https://huggingface.co/datasets/knkarthick/dialogsum) | License: `CC BY-NC-SA 4.0`
- Thread (gốc / sau lọc / bị loại): 670 / 670 / 0
- Action instances: 881 (thiếu 119 so với 1.000)
- Leakage OK: `True` | Khớp hash audit: `True`

| File | Threads | Actions | SHA-256 |
| --- | ---: | ---: | --- |
| `dsc_ai_02_unlabeled.jsonl` | - | - | `04632969637c1577cef94fe1c7a170d7c89d921a092c7688b1b99d6a9a312100` |
| `labeling_sheet_template.csv` | - | - | `4b21e516a7e9314f04b78ee63385f04e086615074b9e06a2f831b645003c87d6` |
| `dsc_ai_02_annotated.jsonl` | - | - | `8b2b76d0c677dcda8e63492c1eda77fa81a6ab7943b84a4752307b3a71f044ad` |
| `processed/dataset_manifest.json` | - | - | `446181228ad9215792bb1e20716a6e1cc267c04d989eb845ee7cdf195b3571e2` |
| `processed/split_ids.json` | - | - | `806bedb5e465678aca2a949600bc8eaa4a822be887903fe7be6c1e3bbb5d8cc1` |
| `processed/leakage_audit.md` | - | - | `fe0bff58bec8e35934d0b673d5ee6c83003f25da1b8acda0f2320d1cddcf6ec3` |
| `processed/dsc_ai_02_train.jsonl` | 469 | 603 | `c4628ce2bd56894e6c5bc152da4f7faeb174d2d5129880502916f14be4a95619` |
| `processed/dsc_ai_02_val.jsonl` | 100 | 136 | `84fd1c77e87a35f7dff949828cba3e27cd1528c2e5b6b4f2328d8183c0fcf3b0` |
| `processed/dsc_ai_02_test.jsonl` | 101 | 142 | `523833a0721692e96ab6ed250a3fcc50e335b15c6aaee11e77301c5e350afc92` |

## DSC-AI-01
- `missing`: Chua co du lieu DSC-AI-01 trong repo; co --shared-with-dsc-ai-01 o TH-12 chi gan co.

## Còn chờ xử lý
- [ ] DSC-AI-02 co 881 actions, thieu 119 so voi moc 1.000.
- [ ] Con 1126 dong prelabel_review_needed va 0 dong trong annotator_id (TH-13).
- [ ] Chua co docs/agreement_report.md (gan kep >= 20% boi 2 nguoi).
- [ ] pilot_ids.txt dang rong.
- [ ] Chua co du lieu DSC-AI-01 (TH-11).
