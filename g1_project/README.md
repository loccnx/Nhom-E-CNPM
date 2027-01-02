# G1 - DSC-AI-02 (gán nhãn, chia split, leakage audit)

## Cài một lần
1. Cài Python (tick "Add Python to PATH").
2. Mở thư mục này bằng VS Code (File > Open Folder), cài extension Python.
3. Terminal: `python -m pip install -r requirements.txt`

## Chạy (Ctrl+Shift+D, chọn cấu hình, bấm F5)
1. **Tạo file gán nhãn** - chỉ chạy một lần, chạy lại sẽ mất nhãn.
2. Gán nhãn vào `data/dsc_ai_02/labeling_sheet_template.csv` theo `labeling_guide.md` (lưu CSV UTF-8). Ghi mã thread gán thử vào `pilot_ids.txt`, mỗi dòng một mã.
3. **Gộp nhãn**, rồi **Chia split lần đầu**.
4. Sau khi sửa nhãn: **Gộp nhãn**, rồi **Kiểm tra lại (giữ split cũ)**.

Không dùng VS Code thì nhấp đúp `1_tao_file_gan_nhan.bat` và `2_gop_va_chia.bat`.

## Kết quả (data/dsc_ai_02/processed)
`split_ids.json`, `dataset_manifest.json`, `leakage_audit.md`

Nếu lần chia trước chỉ là chạy thử, xóa thư mục `processed` trước khi chia chính thức.
Thư mục `data/` bị .gitignore chặn; muốn nộp 3 file kết quả thì dùng `git add -f`.
