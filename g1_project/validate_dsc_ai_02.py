#!/usr/bin/env python3
"""
Automated Integrity Audit for DSC-AI-02 dataset (TH-12 / TH-13).
Compatible with g1_project 15-column schema (label + is_no_action) and ';' or ',' separators.
Zero external dependencies (Python 3 standard library only).

Usage:
    python validate_dsc_ai_02.py
    python validate_dsc_ai_02.py --csv data/dsc_ai_02/labeling_sheet_template.csv
    python validate_dsc_ai_02.py --strict-review
"""

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

REQUIRED_COLUMNS = [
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

VALID_LABELS = {"positive", "negative", "unknown", "abstained"}
VALID_STATUSES = {"proposed", "agreed", "cancelled", "done"}
VALID_HARD_CASES = {
    "relative_date_tz",
    "owner_without_mention",
    "deadline_changed",
    "cancelled_action",
    "question_not_commitment",
}
UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
MSG_ID_RE = re.compile(r"\[(\d+)\]")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def validate_csv(csv_path: Path, strict_review: bool = False) -> int:
    if not csv_path.exists():
        print(f"[ERROR] File not found: {csv_path}")
        return 1

    errors = defaultdict(list)
    threads_tz = {}
    thread_flags = defaultdict(set)
    thread_action_count = Counter()
    seen_action_ids = set()

    label_counts = Counter()
    status_counts = Counter()
    hard_case_counts = Counter()
    annotator_counts = Counter()

    total_rows = 0
    action_rows = 0
    no_action_rows = 0
    owner_known = 0
    owner_unknown = 0
    has_due = 0
    no_due = 0
    combo_hard_rows = 0
    combo_hard_threads = set()
    pii_threads = set()

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
        if missing_cols:
            print(f"[ERROR] Missing required columns: {missing_cols}")
            return 1

        for row_num, row in enumerate(reader, start=2):
            total_rows += 1
            tid = (row.get("thread_id") or "").strip()
            tz = (row.get("timezone") or "").strip()
            members_raw = (row.get("allowed_members_json") or "").strip()
            preview = row.get("messages_preview") or ""
            label = (row.get("label") or "").strip().lower()
            is_no_action = (row.get("is_no_action") or "").strip().lower()
            action_id = (row.get("action_id") or "").strip()
            span_text = (row.get("span_text") or "").strip()
            evidence_raw = (row.get("evidence_message_ids") or "").strip()
            owner_id = (row.get("owner_id") or "").strip()
            due_at = (row.get("due_at_utc") or "").strip()
            status = (row.get("status") or "").strip().lower()
            hard_cases_raw = (row.get("hard_cases") or "").strip()
            annotator_id = (row.get("annotator_id") or "").strip()

            if not tid:
                errors["missing_thread_id"].append(f"Row {row_num}")
                continue

            threads_tz.setdefault(tid, tz)
            annotator_counts[annotator_id or "(empty)"] += 1

            # 1. Email PII check
            if EMAIL_RE.search(preview) and tid not in pii_threads:
                pii_threads.add(tid)
                errors["email_pii"].append(f"Row {row_num} ({tid})")

            # 2. Parse allowed_members_json
            allowed_ids = set()
            try:
                members = json.loads(members_raw)
                for m in members:
                    allowed_ids.add(str(m["user_id"]))
            except Exception as exc:
                errors["bad_members_json"].append(f"Row {row_num} ({tid}): {exc}")

            # 3. label & is_no_action consistency check
            if label not in VALID_LABELS:
                errors["bad_label"].append(f"Row {row_num} ({tid}): '{label}'")
            else:
                label_counts[label] += 1

            if is_no_action not in {"true", "false"}:
                errors["bad_is_no_action"].append(
                    f"Row {row_num} ({tid}): got '{is_no_action}' (expected 'true'/'false')"
                )
            else:
                thread_flags[tid].add(is_no_action)
                if is_no_action == "true" and label != "negative":
                    errors["bad_label"].append(
                        f"Row {row_num} ({tid}): is_no_action=true but label='{label}'"
                    )
                if is_no_action == "false" and label != "positive":
                    errors["bad_label"].append(
                        f"Row {row_num} ({tid}): is_no_action=false but label='{label}'"
                    )

            # 4. Unique action_id check
            if action_id:
                if action_id in seen_action_ids:
                    errors["duplicate_action_id"].append(f"Row {row_num} ({tid}): {action_id}")
                seen_action_ids.add(action_id)
            else:
                errors["missing_action_id"].append(f"Row {row_num} ({tid})")

            # 5. Action vs No-action checks
            if is_no_action == "true":
                no_action_rows += 1
                non_empty_action_fields = [
                    name
                    for name, val in [
                        ("span_text", span_text),
                        ("evidence_message_ids", evidence_raw),
                        ("owner_id", owner_id),
                        ("due_at_utc", due_at),
                        ("status", status),
                    ]
                    if val
                ]
                if non_empty_action_fields:
                    errors["no_action_has_values"].append(
                        f"Row {row_num} ({tid}): non-empty {non_empty_action_fields}"
                    )
            elif is_no_action == "false":
                action_rows += 1
                thread_action_count[tid] += 1

                if not span_text:
                    errors["missing_span_text"].append(f"Row {row_num} ({tid})")

                # Check evidence_message_ids (accepts ';' or ',') against [ID] in messages_preview
                valid_msg_ids = set(MSG_ID_RE.findall(preview))
                ev_ids = [x.strip() for x in re.split(r"[,;\s]+", evidence_raw) if x.strip()]
                if not ev_ids:
                    errors["bad_evidence_ids"].append(f"Row {row_num} ({tid}): empty evidence_message_ids")
                else:
                    invalid_ev = [e for e in ev_ids if e not in valid_msg_ids]
                    if invalid_ev:
                        errors["bad_evidence_ids"].append(
                            f"Row {row_num} ({tid}): {invalid_ev} not in preview IDs"
                        )

                # Check owner_id
                if owner_id == "unknown":
                    owner_unknown += 1
                elif owner_id in allowed_ids:
                    owner_known += 1
                else:
                    errors["bad_owner_id"].append(
                        f"Row {row_num} ({tid}): '{owner_id}' not in {sorted(allowed_ids)} or 'unknown'"
                    )

                # Check due_at_utc
                if due_at:
                    has_due += 1
                    if not UTC_RE.match(due_at):
                        errors["bad_due_at_utc"].append(f"Row {row_num} ({tid}): '{due_at}'")
                    else:
                        try:
                            datetime.strptime(due_at, "%Y-%m-%dT%H:%M:%SZ")
                        except ValueError:
                            errors["bad_due_at_utc"].append(f"Row {row_num} ({tid}): invalid date '{due_at}'")
                else:
                    no_due += 1

                # Check status
                if status in VALID_STATUSES:
                    status_counts[status] += 1
                else:
                    errors["bad_status"].append(f"Row {row_num} ({tid}): '{status}'")

            # 6. Check hard_cases
            if hard_cases_raw:
                hcs = [x.strip() for x in re.split(r"[,;\s]+", hard_cases_raw) if x.strip()]
                invalid_hcs = [h for h in hcs if h not in VALID_HARD_CASES]
                if invalid_hcs:
                    errors["bad_hard_cases"].append(f"Row {row_num} ({tid}): {invalid_hcs}")
                for h in hcs:
                    hard_case_counts[h] += 1
                if len(set(hcs)) >= 2:
                    combo_hard_rows += 1
                    combo_hard_threads.add(tid)

            # 7. Optional strict human review check (for TH-13 completion)
            if strict_review and (not annotator_id or annotator_id == "prelabel_review_needed"):
                errors["unreviewed_rows"].append(f"Row {row_num} ({tid})")

    for tid, flags in thread_flags.items():
        if len(flags) > 1:
            errors["mixed_thread_flags"].append(f"{tid}: {sorted(flags)}")

    total_threads = len(threads_tz)
    action_threads = sum(1 for tid in threads_tz if thread_action_count[tid] > 0)
    tz_counts = Counter(threads_tz.values())

    print("=" * 72)
    print("DSC-AI-02 AUTOMATED INTEGRITY AUDIT (TH-12 / TH-13)")
    print("=" * 72)
    print(f"File       : {csv_path}")
    print(f"Size       : {csv_path.stat().st_size:,} bytes")
    print(f"SHA-256    : {sha256_file(csv_path)}")
    print("-" * 72)
    print("1. CHECK RESULTS (INTEGRITY)")
    check_summary = [
        ("evidence_message_ids khớp [ID] trong messages_preview", len(errors["bad_evidence_ids"])),
        ("owner_id thuộc allowed_members_json hoặc 'unknown'", len(errors["bad_owner_id"])),
        ("due_at_utc chuẩn ISO-8601 UTC", len(errors["bad_due_at_utc"])),
        ("status thuộc {proposed, agreed, cancelled, done}", len(errors["bad_status"])),
        ("hard_cases thuộc đúng 5 mã quy ước", len(errors["bad_hard_cases"])),
        ("Rò rỉ email PII trong messages_preview", len(errors["email_pii"])),
        ("label & is_no_action hợp lệ, nhất quán theo thread", len(errors["bad_label"]) + len(errors["bad_is_no_action"]) + len(errors["mixed_thread_flags"]) + len(errors["no_action_has_values"])),
        ("action_id duy nhất & span_text đầy đủ", len(errors["duplicate_action_id"]) + len(errors["missing_action_id"]) + len(errors["missing_span_text"])),
    ]
    if strict_review:
        check_summary.append(("Đã được người review (không còn prelabel_review_needed)", len(errors["unreviewed_rows"])))

    total_errors = 0
    for label_text, cnt in check_summary:
        total_errors += cnt
        badge = "PASS" if cnt == 0 else "FAIL"
        print(f"  [{badge}] {label_text:<56} | errors: {cnt}")

    print("-" * 72)
    print("2. DATASET SUMMARY & DATA-04 FLOOR")
    print(f"  Total data rows       : {total_rows}")
    print(f"  Total threads         : {total_threads}  (DATA-04 floor >= 500 -> {'PASS' if total_threads >= 500 else 'NEED MORE'})")
    print(f"  Action threads        : {action_threads} ({action_threads / total_threads * 100:.2f}%)")
    print(f"  No-action threads     : {no_action_rows} ({no_action_rows / total_threads * 100:.2f}%)")
    print(f"  Total action instances: {action_rows}  (DATA-04 floor >= 1000 -> {'PASS' if action_rows >= 1000 else f'SHORT BY {1000 - action_rows}'})")
    print(f"  Label distribution    : {dict(label_counts)}")
    print(f"  Owner known / unknown : {owner_known} / {owner_unknown}")
    print(f"  Due present / empty   : {has_due} / {no_due}")
    print(f"  Status distribution   : {dict(status_counts)}")
    print(f"  Hard cases            : {dict(hard_case_counts)}")
    print(f"  Combo >= 2 hard cases : {combo_hard_rows} rows across {len(combo_hard_threads)} threads")
    print(f"  Timezones             : {dict(tz_counts)}")
    print(f"  Annotators            : {dict(annotator_counts)}")

    if total_errors > 0:
        print("-" * 72)
        print("3. ERROR DETAILS (showing up to 10 per category)")
        for key, items in errors.items():
            if items:
                print(f"  * {key} ({len(items)}):")
                for msg in items[:10]:
                    print(f"      - {msg}")
        print("=" * 72)
        print(f"FINAL RESULT: FAILED ({total_errors} error(s) found)")
        return 1

    print("=" * 72)
    print("FINAL RESULT: PASSED (0 integrity errors)")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Validate DSC-AI-02 labeling CSV.")
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path("data/dsc_ai_02/labeling_sheet_template.csv"),
        help="Path to labeling_sheet_template.csv",
    )
    parser.add_argument(
        "--strict-review",
        action="store_true",
        help="Also fail if any row still has annotator_id='prelabel_review_needed'",
    )
    args = parser.parse_args()
    return validate_csv(args.csv, strict_review=args.strict_review)


if __name__ == "__main__":
    sys.exit(main())
