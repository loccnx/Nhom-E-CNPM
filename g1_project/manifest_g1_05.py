"""G1-05 (TH-15) - Tong hop dataset_manifest.json cho cong G1.

Khong ghi de data/dsc_ai_02/processed/dataset_manifest.json de giu nguyen
SHA-256 da ghi trong leakage_audit.md.

Chay trong thu muc g1_project/:
    python manifest_g1_05.py --output dataset_manifest.json --report REPORT_TH15_GATE_G1.md
"""
import argparse, csv, hashlib, json, re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
AUDIT_HASH_RE = re.compile(r"SHA-256 dataset_manifest\.json:\s*`([0-9a-fA-F]{64})`")
SPLITS = ("train", "val", "test")

CSV_SCHEMA = {
    "thread_id": "string (THR-XXXX, group key)",
    "timezone": "string (IANA timezone)",
    "allowed_members_json": "json array[{user_id, name}]",
    "messages_preview": "string",
    "label": "positive | negative | unknown | abstained",
    "is_no_action": "true | false",
    "action_id": "string (ACT-XXXX-N)",
    "span_text": "string",
    "evidence_message_ids": "string (ngan cach bang ';')",
    "owner_id": "user_id | unknown",
    "due_at_utc": "ISO-8601 UTC | empty",
    "status": "proposed | agreed | cancelled | done",
    "hard_cases": "relative_date_tz | owner_without_mention | deadline_changed | cancelled_action | question_not_commitment",
    "annotator_id": "string",
    "notes": "string",
}


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path):
    with path.open("r", encoding="utf-8-sig") as f:
        return [json.loads(line) for line in f if line.strip()]


def file_info(path, root):
    try:
        rel = path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        rel = path.as_posix()
    if not path.exists():
        return {"path": rel, "exists": False, "sha256": None, "size_bytes": 0}
    return {"path": rel, "exists": True, "sha256": sha256(path), "size_bytes": path.stat().st_size}


def infer_schema(records):
    schema = {}
    for rec in records[:50]:
        for k, v in rec.items():
            if k in schema and schema[k] != "null":
                continue
            schema[k] = ("null" if v is None else "boolean" if isinstance(v, bool)
                         else "number" if isinstance(v, (int, float))
                         else "array" if isinstance(v, list)
                         else "object" if isinstance(v, dict) else "string")
    return schema


def stats_csv(path):
    rows = actions = no_actions = owner_ok = owner_unk = due_yes = due_no = combo_rows = 0
    combo_tids, pii_tids, tz_map = set(), set(), {}
    lbl_by_tid = defaultdict(set)
    row_lbl, status_cnt, hc_cnt, ann_cnt = Counter(), Counter(), Counter(), Counter()

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows += 1
            tid = (r.get("thread_id") or "").strip()
            lbl = (r.get("label") or "").strip().lower()
            is_no = (r.get("is_no_action") or "").strip().lower()
            owner = (r.get("owner_id") or "").strip()
            due = (r.get("due_at_utc") or "").strip()
            st = (r.get("status") or "").strip().lower()
            hc_raw = (r.get("hard_cases") or "").strip()
            ann = (r.get("annotator_id") or "").strip()

            if tid:
                tz_map.setdefault(tid, (r.get("timezone") or "").strip())
                if lbl:
                    lbl_by_tid[tid].add(lbl)
                if EMAIL_RE.search(r.get("messages_preview") or ""):
                    pii_tids.add(tid)

            row_lbl[lbl or "(empty)"] += 1
            ann_cnt[ann or "(empty)"] += 1
            if is_no == "true":
                no_actions += 1
            elif is_no == "false":
                actions += 1
                owner_unk += owner == "unknown"
                owner_ok += bool(owner) and owner != "unknown"
                due_yes += bool(due)
                due_no += not due
                if st:
                    status_cnt[st] += 1

            if hc_raw:
                hcs = [x.strip() for x in re.split(r"[,;\s]+", hc_raw) if x.strip()]
                hc_cnt.update(hcs)
                if len(set(hcs)) >= 2 and tid:
                    combo_rows += 1
                    combo_tids.add(tid)

    thread_lbl = Counter(
        "positive" if "positive" in s else "negative" if "negative" in s else min(s)
        for s in lbl_by_tid.values()
    )
    return {
        "rows": rows, "threads": len(tz_map), "actions": actions, "no_action_rows": no_actions,
        "label_by_thread": dict(thread_lbl.most_common()),
        "label_by_row": dict(row_lbl.most_common()),
        "status": dict(status_cnt.most_common()),
        "owner": {"known": owner_ok, "unknown": owner_unk},
        "due_at_utc": {"present": due_yes, "empty": due_no},
        "hard_cases": dict(hc_cnt.most_common()),
        "combo_ge_2": {"rows": combo_rows, "threads": len(combo_tids)},
        "timezone": dict(Counter(tz_map.values()).most_common()),
        "annotators": dict(ann_cnt.most_common()),
        "email_pii_threads": len(pii_tids),
        "unreviewed_rows": ann_cnt.get("prelabel_review_needed", 0),
        "empty_annotator_rows": ann_cnt.get("(empty)", 0),
    }


def thread_cat(rec):
    for a in rec.get("actions", []):
        if a.get("status") == "cancelled" or {"deadline_changed", "cancelled_action"} & set(a.get("hard_cases", [])):
            return "doi_huy"
    if rec.get("label") in ("unknown", "abstained"):
        return "khong_ro"
    return "no_action" if not rec.get("actions") else "co_action"


def stats_splits(proc_dir, root):
    out = {}
    for s in SPLITS:
        p = proc_dir / f"dsc_ai_02_{s}.jsonl"
        info = file_info(p, root)
        if p.exists():
            recs = read_jsonl(p)
            cats = Counter(thread_cat(r) for r in recs)
            st = Counter(a.get("status") or "(empty)" for r in recs for a in r.get("actions", []))
            info.update({
                "threads": len(recs),
                "actions": sum(len(r.get("actions", [])) for r in recs),
                "categories": {k: cats[k] for k in ("co_action", "doi_huy", "no_action", "khong_ro")},
                "status": dict(st.most_common()),
            })
        out[s] = info
    return out


def check_dsc01(data_dir, root):
    d01 = data_dir / "dsc_ai_01"
    files = sorted(p for p in d01.rglob("*") if p.is_file()) if d01.exists() else []
    if not files:
        return {
            "task_id": "DSC-AI-01", "status": "missing",
            "source_url": None, "license": None, "collected_at": None,
            "schema": {}, "counts": {"raw": 0, "filtered": 0, "rejected": 0}, "files": [],
            "note": "Chua co du lieu DSC-AI-01 trong repo; co --shared-with-dsc-ai-01 o TH-12 chi gan co.",
        }
    items = []
    for p in files:
        e = file_info(p, root)
        if p.suffix.lower() == ".jsonl":
            recs = read_jsonl(p)
            e["records"], e["schema"] = len(recs), infer_schema(recs)
        items.append(e)
    return {
        "task_id": "DSC-AI-01", "status": "pending_check",
        "source_url": None, "license": None, "collected_at": None,
        "schema": next((x["schema"] for x in items if "schema" in x), {}),
        "counts": {"raw": sum(x.get("records", 0) for x in items), "filtered": None, "rejected": None},
        "files": items,
        "note": "Can bo sung source_url, license, split va review (>= 500 cap, >= 100 test).",
    }


def build_manifest(g1_dir, root, collected_at, version=None):
    data_dir = g1_dir / "data"
    ds2 = data_dir / "dsc_ai_02"
    proc = ds2 / "processed"
    unlab_p, csv_p = ds2 / "dsc_ai_02_unlabeled.jsonl", ds2 / "labeling_sheet_template.csv"
    ann_p, pilot_p = ds2 / "dsc_ai_02_annotated.jsonl", g1_dir / "pilot_ids.txt"
    pm_p, sids_p, audit_p = proc / "dataset_manifest.json", proc / "split_ids.json", proc / "leakage_audit.md"
    agree_p = root / "docs" / "agreement_report.md"

    unlab = read_jsonl(unlab_p) if unlab_p.exists() else []
    annot = read_jsonl(ann_p) if ann_p.exists() else []
    cs = stats_csv(csv_p) if csv_p.exists() else {}
    pm = json.loads(pm_p.read_text(encoding="utf-8-sig")) if pm_p.exists() else {}

    # Doi chieu SHA-256 giua processed/dataset_manifest.json va leakage_audit.md
    actual_h = sha256(pm_p) if pm_p.exists() else None
    audit_h = None
    hash_match = None
    if audit_p.exists():
        m = AUDIT_HASH_RE.search(audit_p.read_text(encoding="utf-8-sig"))
        if m:
            audit_h = m.group(1).lower()
            hash_match = actual_h is not None and audit_h == actual_h.lower()

    raw_n = len(unlab)
    clean_n = len(annot) if annot else cs.get("threads", 0)
    rej_n = max(0, raw_n - clean_n) if raw_n else 0
    act_n = sum(len(r.get("actions", [])) for r in annot) if annot else cs.get("actions", 0)
    unrev, emp_ann = cs.get("unreviewed_rows", 0), cs.get("empty_annotator_rows", 0)
    reviewed = bool(cs) and unrev == 0 and emp_ann == 0
    ver = version or ("1.0.0" if reviewed else "0.9.0-prelabel-draft")

    splits = stats_splits(proc, root) if proc.exists() else {}
    t_info = splits.get("test", {})
    t_cats = t_info.get("categories", {})
    pilot_ids = pilot_p.read_text(encoding="utf-8-sig").split() if pilot_p.exists() else []
    ds01 = check_dsc01(data_dir, root)

    srcs = sorted({r.get("source_dataset", "") for r in unlab if r.get("source_dataset")})
    urls = sorted({r.get("source_url", "") for r in unlab if r.get("source_url")})
    lics = sorted({r.get("license", "") for r in unlab if r.get("license")})

    checks = {
        "dsc02_threads_ge_500": clean_n >= 500,
        "dsc02_actions_ge_1000": act_n >= 1000,
        "dsc02_test_ge_100": t_info.get("threads", 0) >= 100,
        "dsc02_test_has_no_action": t_cats.get("no_action", 0) > 0,
        "dsc02_test_has_doi_huy": t_cats.get("doi_huy", 0) > 0,
        "dsc02_leakage_ok": bool(pm.get("leakage_passed", False)),
        "dsc02_audit_hash_match": bool(hash_match),
        "dsc02_no_email_pii": cs.get("email_pii_threads", -1) == 0,
        "dsc02_human_reviewed": reviewed,
        "agreement_report_exists": agree_p.exists(),
        "pilot_ids_nonempty": bool(pilot_ids),
        "dsc01_exists": ds01["status"] != "missing",
    }
    pending = []
    if act_n < 1000:
        pending.append(f"DSC-AI-02 co {act_n} actions, thieu {1000 - act_n} so voi moc 1.000.")
    if not reviewed:
        pending.append(f"Con {unrev} dong prelabel_review_needed va {emp_ann} dong trong annotator_id (TH-13).")
    if not agree_p.exists():
        pending.append("Chua co docs/agreement_report.md (gan kep >= 20% boi 2 nguoi).")
    if not pilot_ids:
        pending.append("pilot_ids.txt dang rong.")
    if ds01["status"] == "missing":
        pending.append("Chua co du lieu DSC-AI-01 (TH-11).")
    if pm_p.exists() and hash_match is False:
        pending.append("SHA-256 cua processed/dataset_manifest.json lech voi leakage_audit.md.")

    artifacts = {k: file_info(p, root) for k, p in {
        "labeling_guide_g1": g1_dir / "labeling_guide.md",
        "labeling_guide_docs": root / "docs" / "labeling" / "labeling_guide.md",
        "report_th12": root / "docs" / "REPORT_TH12_DSC_AI_02_DATA.md",
        "agreement_report": agree_p,
        "pilot_ids": pilot_p,
        "processed_manifest": pm_p,
        "split_ids": sids_p,
        "leakage_audit": audit_p,
        "script_convert": g1_dir / "convert_dialogsum_to_dsc_ai_02.py",
        "script_validate": g1_dir / "validate_dsc_ai_02.py",
        "script_split": g1_dir / "split_audit_g1_04.py",
        "script_manifest": Path(__file__),
    }.items()}

    ds02 = {
        "task_id": "DSC-AI-02", "version": ver,
        "source_dataset": srcs[0] if len(srcs) == 1 else srcs,
        "source_url": urls[0] if len(urls) == 1 else urls,
        "license": lics[0] if len(lics) == 1 else lics,
        "consent_pii": f"DialogSum da an danh (u101/Person1...); regex email: {cs.get('email_pii_threads', 'N/A')} thread.",
        "collected_at": collected_at,
        "shared_with_dsc_ai_01_threads": sum(1 for r in unlab if r.get("shared_with_dsc_ai_01")),
        "schema": {"csv_15_cols": CSV_SCHEMA, "jsonl": infer_schema(annot or unlab)},
        "counts": {
            "raw_threads": raw_n, "filtered_threads": clean_n, "rejected_threads": rej_n,
            "rejection_reasons": {} if rej_n == 0 else {"filtered_out": rej_n},
            "csv_rows": cs.get("rows", 0), "actions": act_n,
            "actions_missing_vs_1000": max(0, 1000 - act_n),
            "no_action_threads": cs.get("label_by_thread", {}).get("negative", 0),
            "pilot_ids": len(pilot_ids),
        },
        "label_distribution": {k: cs.get(k, {}) for k in (
            "label_by_thread", "label_by_row", "status", "owner",
            "due_at_utc", "hard_cases", "combo_ge_2", "timezone", "annotators",
        )},
        "split": {
            "method": "group split 70/15/15 truoc augmentation",
            "seed": pm.get("seed"), "ratios": pm.get("ratios"),
            "near_dup_threshold": pm.get("near_dup_threshold"), "min_words": pm.get("min_words"),
            "leakage_passed": pm.get("leakage_passed"), "ready_for_g1": pm.get("ready_for_g1"),
            "audit_hash_match": hash_match, "audit_recorded_hash": audit_h,
        },
        "files": {
            "unlabeled_jsonl": file_info(unlab_p, root),
            "labeling_csv": file_info(csv_p, root),
            "annotated_jsonl": file_info(ann_p, root),
            "splits": splits,
        },
    }

    return {
        "manifest_version": ver, "gate": "G1", "jira": "TH-15",
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "datasets": [ds01, ds02], "artifacts": artifacts,
        "checks": checks, "pending_items": pending,
        "leader_signoff": {
            "status": "pending_review" if all(checks.values()) else "draft",
            "approved_by": "", "approved_at": None,
        },
    }


def write_report(m, path):
    ds1, ds2 = m["datasets"]
    cnt, sp = ds2["counts"], ds2["files"]["splits"]
    rows = [
        ("dsc_ai_02_unlabeled.jsonl", "-", "-", ds2["files"]["unlabeled_jsonl"]["sha256"]),
        ("labeling_sheet_template.csv", "-", "-", ds2["files"]["labeling_csv"]["sha256"]),
        ("dsc_ai_02_annotated.jsonl", "-", "-", ds2["files"]["annotated_jsonl"]["sha256"]),
        ("processed/dataset_manifest.json", "-", "-", m["artifacts"]["processed_manifest"]["sha256"]),
        ("processed/split_ids.json", "-", "-", m["artifacts"]["split_ids"]["sha256"]),
        ("processed/leakage_audit.md", "-", "-", m["artifacts"]["leakage_audit"]["sha256"]),
    ] + [(f"processed/dsc_ai_02_{s}.jsonl", sp.get(s, {}).get("threads", "-"),
          sp.get(s, {}).get("actions", "-"), sp.get(s, {}).get("sha256")) for s in SPLITS]

    lines = [
        "# Tóm tắt Cổng G1 - TH-15", "",
        f"- Phiên bản: `{m['manifest_version']}` | Trạng thái: `{m['leader_signoff']['status']}`",
        f"- Tạo lúc: {m['created_utc']}",
        f"- Nguồn `DSC-AI-02`: `{ds2['source_dataset']}` ({ds2['source_url']}) | License: `{ds2['license']}`",
        f"- Thread (gốc / sau lọc / bị loại): {cnt['raw_threads']} / {cnt['filtered_threads']} / {cnt['rejected_threads']}",
        f"- Action instances: {cnt['actions']} (thiếu {cnt['actions_missing_vs_1000']} so với 1.000)",
        f"- Leakage OK: `{ds2['split']['leakage_passed']}` | Khớp hash audit: `{ds2['split']['audit_hash_match']}`", "",
        "| File | Threads | Actions | SHA-256 |", "| --- | ---: | ---: | --- |",
    ] + [f"| `{n}` | {t} | {a} | `{h or 'missing'}` |" for n, t, a, h in rows]
    lines += ["", "## DSC-AI-01", f"- `{ds1['status']}`: {ds1['note']}", "", "## Còn chờ xử lý"]
    lines += ([f"- [ ] {x}" for x in m["pending_items"]] or ["- [x] Đã đủ điều kiện tự động, chờ Leader duyệt."])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="G1-05 (TH-15) - tong hop dataset_manifest.json")
    ap.add_argument("--g1-dir", type=Path, default=Path("."))
    ap.add_argument("--repo-root", type=Path, default=None)
    ap.add_argument("--collected-at", default="2026-12-29")
    ap.add_argument("--version", default=None)
    ap.add_argument("--output", type=Path, default=Path("dataset_manifest.json"))
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()

    g1_dir = args.g1_dir.resolve()
    root = args.repo_root.resolve() if args.repo_root else g1_dir.parent
    m = build_manifest(g1_dir, root, args.collected_at, args.version)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Da xuat: %s (sha256=%s)" % (args.output, sha256(args.output)[:12]))
    print("Trang thai: %s | Con cho: %d muc" % (m["leader_signoff"]["status"], len(m["pending_items"])))
    for x in m["pending_items"]:
        print(" - " + x)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        write_report(m, args.report)
        print("Da xuat bao cao: %s" % args.report)


if __name__ == "__main__":
    main()
