"""G1-04 (DATA-03) - DSC-AI-02: group split 70/15/15 chong ro ri + leakage audit.

Dau vao : JSONL da gan nhan (dung schema cua convert_dialogsum_to_dsc_ai_02.py), CHUA augmentation.
Dau ra  : dsc_ai_02_{train,val,test}.jsonl, split_ids.json, dataset_manifest.json, leakage_audit.md

Thread duoc gom chung mot nhom (bat buoc cung split) neu: cung source_original_id, trung noi dung,
co chung mot tin nhan dai, hoac gan trung (Jaccard 5-gram tu >= nguong).

Chay:
  python split_audit_g1_04.py --input data/dsc_ai_02/dsc_ai_02_annotated.jsonl \
      --output-dir data/dsc_ai_02/processed --labeling-csv data/dsc_ai_02/labeling_sheet_template.csv
"""
import argparse
import csv
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

SPLITS = ("train", "val", "test")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return [json.loads(ln) for ln in fh if ln.strip()]


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def tokens(text):
    return re.findall(r"\w+", text.lower())


def bodies(rec):
    return [m.get("body", "") for m in rec.get("messages", [])]


def source_key(rec):
    oid = str(rec.get("source_original_id") or "").strip()
    return (str(rec.get("source_dataset", "")), oid) if oid else None


def shingles(toks, k=5):
    if not toks:
        return set()
    return {" ".join(toks[i:i + k]) for i in range(max(1, len(toks) - k + 1))}


def links(records, thr, min_words):
    """Tra ve {loai_lien_ket: set((tid_a, tid_b))} giua cac thread."""
    by_source, by_body, by_msg = defaultdict(set), defaultdict(set), defaultdict(set)
    grams = {}
    for r in records:
        tid = str(r["thread_id"])
        if source_key(r):
            by_source[source_key(r)].add(tid)
        all_toks = []
        for b in bodies(r):
            t = tokens(b)
            all_toks += t
            if len(t) >= min_words:
                by_msg[" ".join(t)].add(tid)
        if all_toks:
            by_body[" ".join(all_toks)].add(tid)
        grams[tid] = shingles(all_toks)

    def pairs(table):
        return {p for ids in table.values() for p in combinations(sorted(ids), 2)}

    near, index = set(), defaultdict(list)
    for tid in sorted(grams):
        shared = Counter()
        for g in grams[tid]:
            shared.update(index[g])
            index[g].append(tid)
        for other, inter in shared.items():
            if inter / (len(grams[tid]) + len(grams[other]) - inter) >= thr:
                near.add((other, tid))
    return {"cung source_original_id": pairs(by_source), "trung toan bo noi dung": pairs(by_body),
            "chung mot tin nhan dai": pairs(by_msg), "gan trung": near}


def group_threads(tids, all_links):
    parent = {t: t for t in tids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for pairs in all_links.values():
        for a, b in pairs:
            parent[find(a)] = find(b)
    groups = defaultdict(list)
    for t in sorted(tids):
        groups[find(t)].append(t)
    return sorted(groups.values())


def category(rec):
    """Loai ca dung de chia deu: doi/huy, no-action, hay co hanh dong khac."""
    for a in rec.get("actions", []):
        if a.get("status") == "cancelled" or {"deadline_changed", "cancelled_action"} & set(a.get("hard_cases", [])):
            return "doi_huy"
    if rec.get("label") in ("unknown", "abstained"):
        return "khong_ro"
    return "no_action" if not rec.get("actions") else "co_action"


def apportion(total, sizes):
    """Chia `total` cho cac loai ca theo ty le (phuong phap phan du lon nhat)."""
    n = sum(sizes.values())
    quota = {k: total * v / n for k, v in sizes.items()}
    out = {k: int(q) for k, q in quota.items()}
    order = sorted(sizes, key=lambda k: (out[k] - quota[k], k))
    for k in order[:total - sum(out.values())]:
        out[k] += 1
    return out


def assign_splits(records, groups, seed, pilot=frozenset()):
    cat = {str(r["thread_id"]): category(r) for r in records}
    by_cat = defaultdict(list)
    for g in groups:
        cats = {cat[t] for t in g}
        key = next(k for k in ("doi_huy", "co_action", "khong_ro", "no_action") if k in cats)
        by_cat[key].append(g)
    sizes = {k: sum(map(len, v)) for k, v in by_cat.items()}
    n = sum(sizes.values())
    want_test = apportion(math.ceil(n * 0.15 - 1e-9), sizes)
    want_val = apportion(round(n * 0.15), sizes)
    rng = random.Random(seed)
    assign = {}
    for key in sorted(by_cat):
        items = by_cat[key][:]
        rng.shuffle(items)
        filled = {"test": 0, "val": 0}
        for g in items:
            split = "train"
            for s, want in (("test", want_test[key]), ("val", want_val[key])):
                if not pilot.intersection(g) and filled[s] + len(g) <= want:
                    split = s
                    filled[s] += len(g)
                    break
            for t in g:
                assign[t] = split
    return assign


def unlabeled_threads(csv_path):
    """Thread chua gan nhan: khong co span_text nao va is_no_action de trong."""
    seen, done = set(), set()
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            tid = (row.get("thread_id") or "").strip()
            seen.add(tid)
            flag = (row.get("is_no_action") or "").strip().lower()
            if (row.get("span_text") or "").strip() or flag in ("true", "1", "yes", "co"):
                done.add(tid)
    return seen - done


def main():
    ap = argparse.ArgumentParser(description="G1-04 split + leakage audit (DSC-AI-02)")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--labeling-csv", default="", help="CSV gan nhan, de phat hien thread chua gan")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--near-dup-threshold", type=float, default=0.8)
    ap.add_argument("--min-words", type=int, default=8)
    ap.add_argument("--pilot-ids", default="", help="file liet ke thread_id gan thu (moi dong 1 ma), khong vao test")
    ap.add_argument("--frozen-split", default="", help="split_ids.json da khoa, dung lai thay vi chia moi")
    args = ap.parse_args()

    in_path, out_dir = Path(args.input), Path(args.output_dir)
    records = read_jsonl(in_path)
    tids = [str(r["thread_id"]) for r in records]
    repeated = sorted(t for t, c in Counter(tids).items() if c > 1)
    if repeated:
        sys.exit("thread_id bi lap trong dau vao: %s" % repeated[:10])
    augmented = [str(r["thread_id"]) for r in records if r.get("is_augmented") or r.get("parent_thread_id")]
    if augmented:
        sys.exit("Dau vao co %d thread augmentation. Phai chia TRUOC augmentation." % len(augmented))
    out_dir.mkdir(parents=True, exist_ok=True)

    found = links(records, args.near_dup_threshold, args.min_words)
    groups = group_threads(tids, found)
    pilot = set()
    if args.pilot_ids:
        pilot = set(Path(args.pilot_ids).read_text(encoding="utf-8-sig").split())
        if pilot - set(tids):
            sys.exit("thread gan thu khong co trong du lieu: %s" % sorted(pilot - set(tids))[:10])
    if args.frozen_split:
        frozen = json.loads(Path(args.frozen_split).read_text(encoding="utf-8-sig"))
        assign = {t: s for s in SPLITS for t in frozen[s]}
        if set(assign) != set(tids):
            sys.exit("Tap thread khac voi split da khoa: thieu %d, thua %d. Khong chia lai." % (
                len(set(tids) - set(assign)), len(set(assign) - set(tids))))
    else:
        assign = assign_splits(records, groups, args.seed, pilot)

    paths = {}
    for s in SPLITS:
        paths[s] = out_dir / ("dsc_ai_02_%s.jsonl" % s)
        rows = sorted((r for r in records if assign[str(r["thread_id"])] == s), key=lambda r: str(r["thread_id"]))
        write_text(paths[s], "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    ids = {s: sorted(t for t in tids if assign[t] == s) for s in SPLITS}
    ids_path = out_dir / "split_ids.json"
    write_text(ids_path, json.dumps(ids, ensure_ascii=False, indent=2) + "\n")

    # ---- audit: doc lai tu cac file DA GHI ----
    written = {s: read_jsonl(paths[s]) for s in SPLITS}
    where = {str(r["thread_id"]): s for s in SPLITS for r in written[s]}
    all_written = [r for s in SPLITS for r in written[s]]
    checks = []
    total_written = len(all_written)
    checks.append(("Moi thread_id nam dung 1 split, khong mat thread",
                   abs(total_written - len(records)) + (total_written - len(where)), []))
    for name, pairs in links(all_written, args.near_dup_threshold, args.min_words).items():
        bad = sorted((a, b) for a, b in pairs if where[a] != where[b])
        checks.append(("Khong co cap '%s' bi tach sang 2 split" % name, len(bad), bad))
    in_test = sorted(t for t in pilot if where.get(t) == "test")
    checks.append(("Thread gan thu khong nam trong test", len(in_test), in_test))
    leak_ok = all(c[1] == 0 for c in checks)

    cats = {s: Counter(category(r) for r in written[s]) for s in SPLITS}
    actions = sum(len(r.get("actions", [])) for r in all_written)
    pending = unlabeled_threads(args.labeling_csv) & set(tids) if args.labeling_csv else None
    floors = [
        (">= 500 thread", len(records), len(records) >= 500),
        (">= 1000 action instances", actions, actions >= 1000),
        (">= 100 thread test", len(ids["test"]), len(ids["test"]) >= 100),
        ("test co no-action", cats["test"]["no_action"], cats["test"]["no_action"] > 0),
        ("test co doi/huy", cats["test"]["doi_huy"], cats["test"]["doi_huy"] > 0),
        ("khong co du lieu mau (sample_only)", sum(bool(r.get("sample_only")) for r in records),
         not any(r.get("sample_only") for r in records)),
        ("moi thread da duoc gan nhan", "chua kiem tra (thieu --labeling-csv)" if pending is None
         else "con %d thread chua gan" % len(pending), pending is not None and not pending),
    ]
    ready = leak_ok and all(f[2] for f in floors)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    shared = {r.get("source_original_id") or str(r["thread_id"]): assign[str(r["thread_id"])]
              for r in records if r.get("shared_with_dsc_ai_01")}
    manifest = {
        "task": "dsc_ai_02", "gate": "G1-04 / DATA-03", "created": now,
        "seed": args.seed, "ratios": {"train": 0.70, "val": 0.15, "test": 0.15},
        "near_dup_threshold": args.near_dup_threshold, "min_words": args.min_words,
        "script_sha256": sha256_file(Path(__file__)),
        "input": {"file": in_path.name, "sha256": sha256_file(in_path), "threads": len(records)},
        "sources": sorted({"%s | %s" % (r.get("source_dataset", "?"), r.get("license", "chua ghi license"))
                           for r in records}),
        "files": {s: {"file": paths[s].name, "sha256": sha256_file(paths[s]), "threads": len(written[s])}
                  for s in SPLITS},
        "split_ids": {"file": ids_path.name, "sha256": sha256_file(ids_path)},
        "shared_with_dsc_ai_01": {"count": len(shared), "source_id_to_split": shared},
        "leakage_passed": leak_ok, "ready_for_g1": ready,
    }
    manifest_path = out_dir / "dataset_manifest.json"
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

    status = lambda ok: "PASS" if ok else "FAIL"
    md = ["# Leakage Audit - DSC-AI-02 (G1-04 / DATA-03)", "",
          "- Thoi diem: %s" % now,
          "- Seed: %d | nguong gan trung: %.2f | tin nhan dai: >= %d tu" % (
              args.seed, args.near_dup_threshold, args.min_words),
          "- SHA-256 dataset_manifest.json: `%s`" % sha256_file(manifest_path),
          "- **Ro ri du lieu: %s**" % status(leak_ok),
          "- **Du dieu kien qua G1 (cac muc kiem duoc o day): %s**" % ("CO" if ready else "CHUA"), "",
          "## 1. Kiem tra ro ri", "", "| Kiem tra | So vi pham | Ket qua |", "|---|---|---|"]
    md += ["| %s | %d | %s |" % (n, c, status(c == 0)) for n, c, _ in checks]
    md += ["", "Lien ket tim thay truoc khi chia (da duoc gom cung split): "
           + ", ".join("%s: %d cap" % (k, len(v)) for k, v in found.items()),
           "Nhom lon nhat: %d thread." % max(map(len, groups)), "",
           "## 2. Phan bo", "", "| Split | Thread | co_action | doi_huy | no_action | khong_ro |", "|---|---|---|---|---|---|"]
    md += ["| %s | %d | %d | %d | %d | %d |" % (s, len(written[s]), cats[s]["co_action"], cats[s]["doi_huy"],
                                                cats[s]["no_action"], cats[s]["khong_ro"]) for s in SPLITS]
    md += ["", "## 3. Dieu kien san G1", "", "| Dieu kien | Thuc te | Ket qua |", "|---|---|---|"]
    md += ["| %s | %s | %s |" % (n, v, status(ok)) for n, v, ok in floors]
    for n, c, bad in checks:
        if bad:
            md += ["", "Vi pham - %s: %s" % (n, bad[:20])]
    md += ["", "## Gioi han",
           "- Khong phat hien duoc gan trung ve y nghia (dien dat khac); can ra tay mot so mau.",
           "- Bao cao khong in noi dung tin nhan. Kiem tra PII va agreement thuoc cac buoc khac."]
    write_text(out_dir / "leakage_audit.md", "\n".join(md) + "\n")

    print("train=%d val=%d test=%d" % tuple(len(ids[s]) for s in SPLITS))
    print("Ro ri: %s | Du dieu kien G1: %s" % (status(leak_ok), "CO" if ready else "CHUA"))
    sys.exit(0 if leak_ok else 1)


if __name__ == "__main__":
    main()
