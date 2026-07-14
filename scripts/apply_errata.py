#!/usr/bin/env python3
"""Apply errata.json to your own copy of GAIA and emit the GAIA-Verified split.

This repository ships no GAIA content. You supply the dataset; the errata are applied to it.

    # from the Hugging Face hub (you must have accepted the GAIA gate)
    python scripts/apply_errata.py --out gaia_verified.jsonl

    # or from a local copy of 2023/validation/metadata.parquet
    python scripts/apply_errata.py --parquet path/to/metadata.parquet --out gaia_verified.jsonl

Every gold the errata touch is checked against the gold actually present in your copy.
A mismatch aborts: it means the errata were written against a different revision of GAIA
and applying them blind would corrupt the split.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLD_KEY = "Final answer"


def load_gaia(parquet):
    import pyarrow.parquet as pq
    if parquet is None:
        from huggingface_hub import hf_hub_download
        parquet = hf_hub_download(
            repo_id="gaia-benchmark/GAIA",
            filename="2023/validation/metadata.parquet",
            repo_type="dataset",
        )
    return pq.read_table(parquet).to_pylist()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", help="local 2023/validation/metadata.parquet (default: fetch from HF)")
    ap.add_argument("--errata", default=str(ROOT / "errata.json"))
    ap.add_argument("--out", default="gaia_verified.jsonl")
    args = ap.parse_args()

    spec = json.loads(Path(args.errata).read_text())
    errata = {e["task_id"]: e for e in spec["errata"]}
    rows = load_gaia(args.parquet)

    if len(rows) != spec["source_tasks"]:
        print(f"warning: expected {spec['source_tasks']} tasks, your copy has {len(rows)}",
              file=sys.stderr)

    # Refuse to apply errata to a GAIA whose golds have moved under us.
    drift = [
        (t, e["gold"], r[GOLD_KEY])
        for r in rows
        if (t := r["task_id"]) in errata
        for e in [errata[t]]
        if str(r[GOLD_KEY]) != str(e["gold"])
    ]
    if drift:
        print("ABORT: your GAIA copy disagrees with the gold these errata were audited against.\n"
              "The errata are pinned to gaia-benchmark/GAIA 2023/validation as of 2026-07.\n",
              file=sys.stderr)
        for t, expected, found in drift:
            print(f"  {t[:8]}  errata saw {expected!r}  your copy has {found!r}", file=sys.stderr)
        return 1

    missing = set(errata) - {r["task_id"] for r in rows}
    if missing:
        print(f"ABORT: {len(missing)} errata task_ids are absent from your copy: "
              f"{', '.join(sorted(t[:8] for t in missing))}", file=sys.stderr)
        return 1

    out, removed, corrected = [], [], []
    for r in rows:
        e = errata.get(r["task_id"])
        if e is None:
            out.append(r)
            continue
        if e["action"] == "remove":
            removed.append(r["task_id"])
            continue
        r = dict(r)
        r[GOLD_KEY] = e["corrected_gold"]
        r["gaia_verified_original_answer"] = e["gold"]
        corrected.append(r["task_id"])
        out.append(r)

    assert len(removed) == spec["removed"], (len(removed), spec["removed"])
    assert len(corrected) == spec["golds_corrected"], (len(corrected), spec["golds_corrected"])
    assert len(out) == spec["verified_tasks"], (len(out), spec["verified_tasks"])

    with open(args.out, "w") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")

    print(f"GAIA-Verified: {len(out)} tasks "
          f"({len(removed)} removed, {len(corrected)} golds corrected) -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
