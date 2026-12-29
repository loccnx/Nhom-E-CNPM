@echo off
cd /d "%~dp0"
if exist data\dsc_ai_02\labeling_sheet_template.csv (echo File gan nhan da co, khong ghi de.) else (
  python -m pip install -r requirements.txt
  python convert_dialogsum_to_dsc_ai_02.py --source hf --limit 670 --out-dir data/dsc_ai_02 --shared-with-dsc-ai-01
)
pause
