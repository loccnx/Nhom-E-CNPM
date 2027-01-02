"""Convert public DialogSum (knkarthick/dialogsum, CC BY-NC-SA 4.0) into DSC-AI-02 JSONL schema
and export/merge a team-friendly CSV annotation sheet.

Usage:
  1. Download & convert 670 threads from Hugging Face:
     python3 convert_dialogsum_to_dsc_ai_02.py --source hf --limit 670 --out-dir data/dsc_ai_02 --shared-with-dsc-ai-01

  2. Or convert from a local DialogSum CSV/JSONL file:
     python3 convert_dialogsum_to_dsc_ai_02.py --source local --input raw_dialogsum.csv --limit 670 --out-dir data/dsc_ai_02

  3. After team members finish annotating labeling_sheet_template.csv in Excel/Google Sheets, merge labels back:
     python3 convert_dialogsum_to_dsc_ai_02.py --merge-csv data/dsc_ai_02/labeling_sheet_template.csv \
       --base-jsonl data/dsc_ai_02/dsc_ai_02_unlabeled.jsonl \
       --output-jsonl data/dsc_ai_02/dsc_ai_02_annotated.jsonl
"""
import argparse
import csv
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

DEFAULT_TIMEZONES = ["Asia/Ho_Chi_Minh", "UTC", "Asia/Tokyo", "Europe/London"]
DEFAULT_PROJECTS = [
    {"project_id": 10, "name": "ERP Discuss"},
    {"project_id": 11, "name": "Operations & Support"},
]
PERSON_RE = re.compile(r"^#Person(\d+)#\s*:\s*(.*)$")


def parse_dialogsum_dialogue(raw_text: str, base_dt: datetime, msg_id_start: int):
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    speakers = {}
    messages = []
    cur_msg_id = msg_id_start

    for idx, line in enumerate(lines):
        m = PERSON_RE.match(line)
        if m:
            pnum = int(m.group(1))
            body = m.group(2).strip()
        else:
            pnum = 1
            body = line
        uid = 100 + pnum
        uname = f"Person{pnum}"
        speakers[uid] = uname

        # Detect any explicit mention pattern @{PersonX} or PersonX reference if added later
        mentions = []
        for other_uid, other_name in speakers.items():
            if other_uid != uid and f"@{{{other_name.lower()}}}" in body.lower():
                mentions.append(other_uid)

        ts = (base_dt + timedelta(minutes=3 * idx)).strftime("%Y-%m-%dT%H:%M:%SZ")
        messages.append(
            {
                "message_id": cur_msg_id,
                "author_id": uid,
                "timestamp_utc": ts,
                "mention_user_ids": sorted(set(mentions)),
                "body": body,
            }
        )
        cur_msg_id += 1

    allowed_members = [
        {"user_id": uid, "name": name} for uid, name in sorted(speakers.items())
    ]
    return allowed_members, messages, cur_msg_id


def load_dialogsum_records(source: str, local_input: str, limit: int) -> List[Dict]:
    rows = []
    if source == "hf":
        try:
            from datasets import load_dataset
        except ImportError as exc:
            raise SystemExit(
                "Chua cai thu vien 'datasets'. Chay: pip install datasets"
            ) from exc
        ds = load_dataset("knkarthick/dialogsum")
        for split_name in ("train", "validation", "test"):
            for item in ds[split_name]:
                rows.append(
                    {
                        "orig_id": item.get("id", f"{split_name}_{len(rows)}"),
                        "dialogue": item["dialogue"],
                        "summary": item.get("summary", ""),
                        "topic": item.get("topic", ""),
                    }
                )
                if len(rows) >= limit:
                    return rows
    else:
        p = Path(local_input)
        if p.suffix.lower() == ".csv":
            with open(p, "r", encoding="utf-8-sig", newline="") as fh:
                for i, row in enumerate(csv.DictReader(fh)):
                    rows.append(
                        {
                            "orig_id": row.get("id", f"local_{i}"),
                            "dialogue": row["dialogue"],
                            "summary": row.get("summary", ""),
                            "topic": row.get("topic", ""),
                        }
                    )
                    if len(rows) >= limit:
                        break
        else:
            with open(p, "r", encoding="utf-8") as fh:
                for i, line in enumerate(fh):
                    if not line.strip():
                        continue
                    obj = json.loads(line)
                    rows.append(
                        {
                            "orig_id": obj.get("id", f"local_{i}"),
                            "dialogue": obj["dialogue"],
                            "summary": obj.get("summary", ""),
                            "topic": obj.get("topic", ""),
                        }
                    )
                    if len(rows) >= limit:
                        break
    return rows


def export_unlabeled_and_csv(rows: List[Dict], out_dir: Path, shared: bool):
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / "dsc_ai_02_unlabeled.jsonl"
    csv_path = out_dir / "labeling_sheet_template.csv"

    base_start = datetime(2026, 10, 1, 2, 0, 0, tzinfo=timezone.utc)
    msg_id_cursor = 10000

    csv_fields = [
        "thread_id",
        "timezone",
        "allowed_members_json",
        "messages_preview",
        "label",
        "is_no_action",
        "action_id",
        "span_text",
        "evidence_message_ids",
        "owner_id",
        "due_at_utc",
        "status",
        "hard_cases",
        "annotator_id",
        "notes",
    ]

    with open(jsonl_path, "w", encoding="utf-8") as jfh, open(
        csv_path, "w", encoding="utf-8-sig", newline=""
    ) as cfh:
        writer = csv.DictWriter(cfh, fieldnames=csv_fields)
        writer.writeheader()

        for idx, item in enumerate(rows, start=1):
            tid = f"THR-{idx:04d}"
            tz_name = DEFAULT_TIMEZONES[(idx - 1) % len(DEFAULT_TIMEZONES)]
            thread_dt = base_start + timedelta(hours=4 * idx)
            members, messages, msg_id_cursor = parse_dialogsum_dialogue(
                item["dialogue"], thread_dt, msg_id_cursor
            )

            record = {
                "thread_id": tid,
                "source_dataset": "knkarthick/dialogsum",
                "source_url": "https://huggingface.co/datasets/knkarthick/dialogsum",
                "license": "CC BY-NC-SA 4.0",
                "source_original_id": item["orig_id"],
                "shared_with_dsc_ai_01": shared,
                "timezone": tz_name,
                "allowed_members": members,
                "allowed_projects": DEFAULT_PROJECTS,
                "is_no_action": False,
                "messages": messages,
                "actions": [],
            }
            jfh.write(json.dumps(record, ensure_ascii=False) + "\n")

            preview = " | ".join(
                f"[{m['message_id']}] u{m['author_id']} ({m['timestamp_utc']}): {m['body']}"
                for m in messages
            )
            writer.writerow(
                {
                    "thread_id": tid,
                    "timezone": tz_name,
                    "allowed_members_json": json.dumps(members, ensure_ascii=False),
                    "messages_preview": preview,
                    "label": "",
                    "is_no_action": "",
                    "action_id": f"ACT-{idx:04d}-1",
                    "span_text": "",
                    "evidence_message_ids": "",
                    "owner_id": "",
                    "due_at_utc": "",
                    "status": "",
                    "hard_cases": "",
                    "annotator_id": "",
                    "notes": "Them dong cung thread_id neu 1 thread co nhieu action",
                }
            )

    print(f"Exported {len(rows)} unlabeled threads to: {jsonl_path}")
    print(f"Exported team CSV template to: {csv_path}")


VALID_LABELS = {"positive", "negative", "unknown", "abstained"}
VALID_STATUSES = {"proposed", "agreed", "cancelled", "done"}
DUE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?Z$")


def _split_list(raw):
    return [x.strip() for x in re.split(r"[,;\s]+", raw or "") if x.strip()]


def merge_csv_to_jsonl(csv_path: Path, base_jsonl: Path, output_jsonl: Path, allow_partial: bool = False):
    """Gop nhan tu CSV. Co loi thi dung va KHONG ghi file; thread chua gan khong bi coi la no-action."""
    with open(base_jsonl, "r", encoding="utf-8") as fh:
        base = {r["thread_id"]: r for r in (json.loads(ln) for ln in fh if ln.strip())}

    errors = []
    rows_by_tid: Dict[str, list] = {}
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        need = {"thread_id", "label", "span_text", "evidence_message_ids", "owner_id", "due_at_utc", "status"}
        missing = need - set(reader.fieldnames or [])
        if missing:
            raise SystemExit("CSV thieu cot: %s. Dung labeling_sheet_template.csv." % sorted(missing))
        for line_no, row in enumerate(reader, start=2):
            row = {k: (v or "").strip() for k, v in row.items() if k}
            tid = row["thread_id"]
            if tid not in base:
                errors.append(f"dong {line_no}: thread_id '{tid}' khong co trong file goc")
                continue
            label = row["label"].lower()
            if row.get("is_no_action", "").lower() in ("true", "1", "yes", "co"):
                if label and label != "negative":
                    errors.append(f"dong {line_no}: is_no_action=true nhung label={label}")
                label = "negative"
            if not label:
                if row["span_text"]:
                    errors.append(f"dong {line_no}: co span_text nhung thieu label")
                continue
            if label not in VALID_LABELS:
                errors.append(f"dong {line_no}: label '{label}' khong hop le")
                continue
            row["label"], row["_line"] = label, line_no
            rows_by_tid.setdefault(tid, []).append(row)

    merged, unlabeled = [], []
    for tid in sorted(base):
        rec, rows = base[tid], rows_by_tid.get(tid)
        if not rows:
            unlabeled.append(tid)
            continue
        msg_ids = {m["message_id"] for m in rec["messages"]}
        member_ids = {m["user_id"] for m in rec["allowed_members"]}
        actions, thread_hc = [], set()
        positives = [r for r in rows if r["label"] == "positive"]
        others = {r["label"] for r in rows if r["label"] != "positive"}
        if not positives and len(others) > 1:
            errors.append(f"{tid}: cac dong co label mau thuan {sorted(others)}")
        for row in rows:
            hard = _split_list(row.get("hard_cases", ""))
            thread_hc.update(hard)
            where = f"dong {row['_line']} ({tid})"
            if row["label"] != "positive":
                if row["span_text"]:
                    errors.append(f"{where}: label {row['label']} thi phai de trong span_text")
                continue
            if not row["span_text"]:
                errors.append(f"{where}: positive nhung thieu span_text")
            ev = _split_list(row["evidence_message_ids"])
            if not ev or not all(x.isdigit() and int(x) in msg_ids for x in ev):
                errors.append(f"{where}: evidence_message_ids '{row['evidence_message_ids']}' phai la ma so tin trong thread")
            owner = row["owner_id"]
            if owner.isdigit() and int(owner) in member_ids:
                owner = int(owner)
            elif owner.lower() in ("", "unknown"):
                owner = "unknown"
            else:
                errors.append(f"{where}: owner_id '{owner}' phai la user_id so trong thread hoac unknown")
            due = row["due_at_utc"]
            if due.lower() in ("", "null"):
                due = None
            elif not DUE_RE.match(due):
                errors.append(f"{where}: due_at_utc '{due}' phai dang 2026-12-25T10:00:00Z")
            status = row["status"].lower()
            if status not in VALID_STATUSES:
                errors.append(f"{where}: status '{row['status']}' khong hop le")
            actions.append({
                "action_id": row.get("action_id") or f"ACT-{tid}-{len(actions) + 1}",
                "span_text": row["span_text"],
                "evidence_message_ids": [int(x) for x in ev if x.isdigit()],
                "owner_id": owner, "due_at_utc": due, "status": status, "hard_cases": hard,
            })
        rec["label"] = "positive" if positives else sorted(others)[0]
        rec["actions"] = actions
        rec["is_no_action"] = rec["label"] == "negative"
        rec["thread_hard_cases"] = sorted(thread_hc)
        merged.append(rec)

    if unlabeled and not allow_partial:
        errors.append(f"{len(unlabeled)} thread chua gan nhan, vi du: {unlabeled[:10]}")
    if errors:
        print("\n".join(errors[:30]))
        raise SystemExit(f"Co {len(errors)} loi. Chua ghi file ra.")
    with open(output_jsonl, "w", encoding="utf-8") as out:
        for rec in merged:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"Da gop {len(merged)} thread vao {output_jsonl}; bo qua {len(unlabeled)} thread chua gan")


def main():
    parser = argparse.ArgumentParser(description="DialogSum -> DSC-AI-02 converter & CSV merger")
    parser.add_argument("--source", choices=["hf", "local"], default="hf")
    parser.add_argument("--input", default="", help="Local CSV/JSONL path when --source local")
    parser.add_argument("--limit", type=int, default=670, help="Number of threads to export (recommended >= 670)")
    parser.add_argument("--out-dir", default="data/dsc_ai_02")
    parser.add_argument("--shared-with-dsc-ai-01", action="store_true")
    parser.add_argument("--merge-csv", default="", help="Path to annotated CSV to merge back")
    parser.add_argument("--base-jsonl", default="", help="Path to dsc_ai_02_unlabeled.jsonl")
    parser.add_argument("--output-jsonl", default="", help="Output merged annotated JSONL")
    parser.add_argument("--allow-partial", action="store_true", help="Chi gop cac thread da gan (de thu)")
    args = parser.parse_args()

    if args.merge_csv:
        merge_csv_to_jsonl(Path(args.merge_csv), Path(args.base_jsonl), Path(args.output_jsonl),
                           args.allow_partial)
    else:
        rows = load_dialogsum_records(args.source, args.input, args.limit)
        export_unlabeled_and_csv(rows, Path(args.out_dir), args.shared_with_dsc_ai_01)


if __name__ == "__main__":
    main()
