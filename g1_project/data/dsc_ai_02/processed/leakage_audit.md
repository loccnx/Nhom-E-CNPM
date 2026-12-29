# Leakage Audit - DSC-AI-02 (G1-04 / DATA-03)

- Thoi diem: 2026-12-29 12:55:59 UTC
- Seed: 42 | nguong gan trung: 0.80 | tin nhan dai: >= 8 tu
- SHA-256 dataset_manifest.json: `446181228ad9215792bb1e20716a6e1cc267c04d989eb845ee7cdf195b3571e2`
- **Ro ri du lieu: PASS**
- **Du dieu kien qua G1 (cac muc kiem duoc o day): CHUA**

## 1. Kiem tra ro ri

| Kiem tra | So vi pham | Ket qua |
|---|---|---|
| Moi thread_id nam dung 1 split, khong mat thread | 0 | PASS |
| Khong co cap 'cung source_original_id' bi tach sang 2 split | 0 | PASS |
| Khong co cap 'trung toan bo noi dung' bi tach sang 2 split | 0 | PASS |
| Khong co cap 'chung mot tin nhan dai' bi tach sang 2 split | 0 | PASS |
| Khong co cap 'gan trung' bi tach sang 2 split | 0 | PASS |
| Thread gan thu khong nam trong test | 0 | PASS |

Lien ket tim thay truoc khi chia (da duoc gom cung split): cung source_original_id: 0 cap, trung toan bo noi dung: 2 cap, chung mot tin nhan dai: 6 cap, gan trung: 2 cap
Nhom lon nhat: 2 thread.

## 2. Phan bo

| Split | Thread | co_action | doi_huy | no_action | khong_ro |
|---|---|---|---|---|---|
| train | 469 | 250 | 48 | 171 | 0 |
| val | 100 | 53 | 10 | 37 | 0 |
| test | 101 | 55 | 9 | 37 | 0 |

## 3. Dieu kien san G1

| Dieu kien | Thuc te | Ket qua |
|---|---|---|
| >= 500 thread | 670 | PASS |
| >= 1000 action instances | 881 | FAIL |
| >= 100 thread test | 101 | PASS |
| test co no-action | 37 | PASS |
| test co doi/huy | 9 | PASS |
| khong co du lieu mau (sample_only) | 0 | PASS |
| moi thread da duoc gan nhan | con 0 thread chua gan | PASS |

## Gioi han
- Khong phat hien duoc gan trung ve y nghia (dien dat khac); can ra tay mot so mau.
- Bao cao khong in noi dung tin nhan. Kiem tra PII va agreement thuoc cac buoc khac.
