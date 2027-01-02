@echo off
cd /d "%~dp0"
set D=data\dsc_ai_02
python convert_dialogsum_to_dsc_ai_02.py --merge-csv data/dsc_ai_02/labeling_sheet_template.csv --base-jsonl data/dsc_ai_02/dsc_ai_02_unlabeled.jsonl --output-jsonl data/dsc_ai_02/dsc_ai_02_annotated.jsonl
if errorlevel 1 goto end
set FROZEN=
if exist %D%\processed\split_ids.json set FROZEN=--frozen-split %D%\processed\split_ids.json
python split_audit_g1_04.py --input data/dsc_ai_02/dsc_ai_02_annotated.jsonl --output-dir data/dsc_ai_02/processed --labeling-csv data/dsc_ai_02/labeling_sheet_template.csv --pilot-ids pilot_ids.txt %FROZEN%
:end
pause
