#!/usr/bin/env python3
"""Build the GAIA-Verified dataset for upload to a GATED Hugging Face repo.

Reads your own GAIA copy, applies errata.json, and stages a directory that mirrors GAIA's own
layout, so any harness pointed at GAIA works on GAIA-Verified by swapping one repo id.

    gaia_verified_hf/
      README.md                             dataset card (gating is enabled by its YAML)
      2023/validation/metadata.parquet      147 rows
      2023/validation/<attachments>         only the files still referenced

GAIA is gated and its authors ask that it not be reshared "outside of a gated or private
repository on the HF hub". A gated HF repo is therefore the only place this may be published.
This script does not upload; it prints the command.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from apply_errata import GOLD_KEY

ROOT = Path(__file__).resolve().parent.parent

CARD = """---
pretty_name: GAIA-Verified
extra_gated_heading: Acknowledge GAIA's terms to access GAIA-Verified
extra_gated_prompt: >-
  GAIA-Verified is derived from [GAIA](https://huggingface.co/datasets/gaia-benchmark/GAIA)
  and is redistributed here under GAIA's own condition that the validation set not be reshared
  outside a gated or private repository on the HF hub. By accessing it you agree to the same
  terms you would accept for GAIA, including not resharing it in a crawlable format.
extra_gated_fields:
  I agree to not reshare this dataset in a crawlable format: checkbox
  I agree to the terms of the original GAIA dataset: checkbox
task_categories:
  - question-answering
language:
  - en
tags:
  - agents
  - benchmark
  - gaia
configs:
  - config_name: 2023_all
    default: true
    data_files:
      - split: validation
        path: 2023/validation/metadata.parquet
  - config_name: 2023_level1
    data_files:
      - split: validation
        path: 2023/validation/metadata.level1.parquet
  - config_name: 2023_level2
    data_files:
      - split: validation
        path: 2023/validation/metadata.level2.parquet
  - config_name: 2023_level3
    data_files:
      - split: validation
        path: 2023/validation/metadata.level3.parquet
---

# GAIA-Verified

**A corrected subset of GAIA's validation split: {kept} of the original {total} tasks.**

{n_defect} of GAIA's {total} validation tasks ({pct:.1f}%) are defective. {n_rm} could not be
salvaged and were removed; {n_gold} had a gold answer that is simply wrong and were corrected.
Questions were never rewritten and the scorer was never patched.

| | |
|---|---|
| Defective | **{n_defect} / {total} ({pct:.1f}%)** |
| Removed | {n_rm} |
| Golds corrected | {n_gold} |
| **GAIA-Verified** | **{kept} tasks** |

Every verdict, with its evidence, is in the audit: **{repo_url}**

## What changed

- **Source has drifted or died.** Gold was right when annotated; the web has since moved —
  databases recomputed, records backfilled, pages deleted, affordances retired.
- **Question does not yield the gold.** Read the question literally and you get a different
  answer than the annotator recorded.
- **Gold was wrong when written.** Plain annotator error, provable then and now.
- **Gold breaks GAIA's own answer-format rule.** GAIA's prompt forbids articles; two golds
  require one, and the scorer never strips them, so a compliant model could not pass.

Staleness and question-wording dominate; outright annotator error is the minority. GAIA is not
sloppily built — it is built on a web that has moved.

## Use it

```python
from datasets import load_dataset
ds = load_dataset("{repo_id}", "2023_all", split="validation")   # {kept} tasks
```

The configs mirror GAIA's (`2023_all`, `2023_level1`, `2023_level2`, `2023_level3`), so an
existing harness works by swapping the dataset id.

## Schema

Identical to GAIA, plus one column. The {n_gold} corrected rows carry
`gaia_verified_original_answer`, holding the value that `Final answer` replaced. Every other row
is byte-identical to GAIA.

## Provenance

Derived from `gaia-benchmark/GAIA`, `2023/validation`, revision `682dd723`. Audited July 2026.
The corrections are reproducible from the errata alone — see the repo above — so you can rebuild
this dataset from your own copy of GAIA rather than trusting this one.

## Citation

Cite GAIA. This is an errata layer over their work, not a new benchmark.

```bibtex
@misc{{mialon2023gaia,
  title={{GAIA: a benchmark for General AI Assistants}},
  author={{Mialon, Gr\\'egoire and Fourrier, Cl\\'ementine and Swift, Craig and Wolf, Thomas
          and LeCun, Yann and Scialom, Thomas}},
  year={{2023}}, eprint={{2311.12983}}, archivePrefix={{arXiv}}
}}
```
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True,
                    help="your GAIA snapshot dir (the one containing 2023/validation/)")
    ap.add_argument("--out", default=str(ROOT / "gaia_verified_hf"))
    ap.add_argument("--repo-url", default="https://github.com/anirudhvenu/gaia-verified")
    ap.add_argument("--repo-id", default="anivenu/gaia-verified")
    args = ap.parse_args()

    snap = Path(args.snapshot)
    src = snap / "2023" / "validation"
    if not (src / "metadata.parquet").exists():
        sys.exit(f"no metadata.parquet under {src}")

    spec = json.loads((ROOT / "errata.json").read_text())
    errata = {e["task_id"]: e for e in spec["errata"]}
    rows = pq.read_table(src / "metadata.parquet").to_pylist()

    drift = [(r["task_id"], errata[r["task_id"]]["gold"], r[GOLD_KEY]) for r in rows
             if r["task_id"] in errata and str(r[GOLD_KEY]) != str(errata[r["task_id"]]["gold"])]
    if drift:
        sys.exit(f"ABORT: {len(drift)} golds in your GAIA copy disagree with the errata.")

    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    dst = out / "2023" / "validation"
    dst.mkdir(parents=True)

    # Filter and patch GAIA's own Arrow table rather than rebuilding it from dicts: that
    # preserves the schema exactly, including the field order inside `Annotator Metadata`.
    # Round-tripping through Python would alphabetize the struct's fields and silently
    # produce a dataset whose schema is not the one every GAIA harness expects.
    table = pq.read_table(src / "metadata.parquet")
    ids = table.column("task_id").to_pylist()
    keep_mask = [errata.get(t, {}).get("action") != "remove" for t in ids]
    table = table.filter(pa.array(keep_mask))

    ids = table.column("task_id").to_pylist()
    answers = table.column(GOLD_KEY).to_pylist()
    originals = [None] * len(ids)
    corrected = 0
    for i, t in enumerate(ids):
        e = errata.get(t)
        if e:
            originals[i] = e["gold"]
            answers[i] = e["corrected_gold"]
            corrected += 1
    table = table.set_column(table.schema.get_field_index(GOLD_KEY), GOLD_KEY,
                             pa.array(answers, type=pa.string()))
    table = table.append_column("gaia_verified_original_answer",
                                pa.array(originals, type=pa.string()))

    files = 0
    for fn in table.column("file_name").to_pylist():
        if fn:
            shutil.copy2(src / fn, dst / fn)
            files += 1

    assert table.num_rows == spec["verified_tasks"], (table.num_rows, spec["verified_tasks"])
    assert corrected == spec["golds_corrected"], (corrected, spec["golds_corrected"])

    # Mirror GAIA's own config layout so a harness can swap the repo id and nothing else.
    pq.write_table(table, dst / "metadata.parquet")
    levels = table.column("Level").to_pylist()
    for lvl in ("1", "2", "3"):
        sub = table.filter(pa.array([str(x) == lvl for x in levels]))
        pq.write_table(sub, dst / f"metadata.level{lvl}.parquet")
        print(f"   level{lvl}: {sub.num_rows} tasks")
    kept = table

    n = spec["source_tasks"]
    (out / "README.md").write_text(CARD.format(
        kept=spec["verified_tasks"], total=n, n_defect=spec["defective"],
        n_rm=spec["removed"], n_gold=spec["golds_corrected"],
        pct=spec["defective"] / n * 100, repo_url=args.repo_url, repo_id=args.repo_id))

    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"-> {out}")
    print(f"   {len(kept)} tasks, {corrected} golds corrected, {files} attachments, "
          f"{size/1e6:.1f} MB")
    print("\nThe card enables gating on push. Upload with:\n")
    print(f'  hf upload <user>/gaia-verified {out} . --repo-type=dataset --private')
    print("\nThen in repo Settings: confirm 'Gated: Automatic', and only then make it public.")


if __name__ == "__main__":
    main()
