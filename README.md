# GAIA-Verified

**One in six GAIA validation tasks is scored wrong. This fixes them.**

[GAIA](https://huggingface.co/datasets/gaia-benchmark/GAIA) is a widely used benchmark for AI
agents — 165 real-world tasks, graded by exact string match. All 165 were re-audited here.

**27 of them (16.4%) are defective**: they mark a correct answer wrong, or a wrong answer right.
That is larger than the gap between most frontier models, so a few points of difference on GAIA
can be an artifact of the benchmark rather than a fact about the agent.

| | |
|---|---|
| Defective | **27 / 165 (16.4%)** |
| Removed | 18 |
| Gold answers corrected | 9 |
| Questions rewritten | 0 |
| Scoring changes | 0 |
| **GAIA-Verified** | **147 tasks** |

**The cleaned dataset:** [`anivenu/gaia-verified`](https://huggingface.co/datasets/anivenu/gaia-verified)
· **The evidence, task by task:** [`gold_audit.md`](gold_audit.md)
· **The machine-readable diff:** [`errata.json`](errata.json)

## What went wrong

**GAIA is not sloppily built. It is built on a web that has moved.** Staleness and question
wording account for two-thirds of the defects; outright annotator error is the minority.

| | n | |
|---|---|---|
| Source has drifted or died | 10 | The gold was right when written. Databases have since been recomputed, records backfilled, pages deleted. One task asks which two ASEAN capitals are furthest apart — Timor-Leste joined ASEAN in 2025 and the answer changed. |
| Question does not yield the gold | 8 | The annotator solved a question subtly different from the one they wrote. One asks for a price "without adjusting for stock split" and gives the split-adjusted answer. |
| Gold was wrong when written | 6 | Plain error, provable then and now. One gold misspells the answer it decrypts to. |
| Gold breaks GAIA's own format rule | 2 | GAIA instructs models to omit articles; these golds require one. A model that follows the instructions cannot pass. |
| More than one answer is correct | 1 | A chess position with two winning moves. Exact-match accepts one. |

## How it was fixed

**Questions are never rewritten.** Rewriting a question means authoring new benchmark content —
the human provenance is lost and the burden shifts to proving the new wording is right. A defect
is repaired only by correcting the gold to what the question *literally* asks. Otherwise the task
is removed. This is what SWE-bench Verified did.

**The scorer is never patched.** Where a gold breaks GAIA's own formatting rule, the gold is
corrected — not the scorer taught to forgive it. Loosening the scorer would hand a point to a
model that ignored its instructions.

**A gold is corrected only if the correction is stable.** Four tasks have a computable answer
today that would expire at the next data refresh — the World Bank, USGS, ORCID and PubChem all
keep revising history. Those are removed, not patched.

## Use it

```python
from datasets import load_dataset
ds = load_dataset("anivenu/gaia-verified", split="validation")   # 147 tasks
```

The schema is identical to GAIA, so an existing harness works by swapping the dataset id. The 9
corrected rows carry `gaia_verified_original_answer` recording the value that was replaced.

To build it yourself from your own copy of GAIA instead of trusting ours:

```bash
pip install pyarrow huggingface_hub
python scripts/apply_errata.py --out gaia_verified.jsonl
```

That refuses to run if your copy of GAIA disagrees with what the errata were audited against.

## What to trust

The audit is **model-independent**: a task is defective or not regardless of whether any system
fails it. Difficulty is not a defect. 26 of the 27 defects were verified directly — the gold
recomputed, the source fetched, the audio transcribed — rather than argued.

**16.4% is a floor, not a ceiling.** SWE-bench Verified used three annotators per task; most
tasks here were audited once. One defect was missed entirely on the first pass and caught by a
stranger's unanswered bug report: we recomputed all 45 ASEAN capital pairs correctly and never
thought to re-check the membership list those pairs range over. Verifying the arithmetic while
trusting the premise is a real failure mode, and there is likely more of it.

Every clean verdict is listed in [`gold_audit.md`](gold_audit.md) with its reasoning, so the
judgements can be checked rather than trusted.

## Provenance and terms

Derived from `gaia-benchmark/GAIA`, `2023/validation`, revision `682dd723`. Audited July 2026.

This repository contains **no GAIA data** — only the corrections. GAIA's authors ask that the
validation set not be reshared in a crawlable format, so the clean tasks' gold answers are
redacted from the audit, and the full dataset is published only behind Hugging Face's gate. This
follows ImageNet-ReaL, which shipped corrected labels for a gated dataset it did not redistribute.

The corrections and scripts are MIT ([`LICENSE`](LICENSE)). GAIA is a separate work by its own
authors; cite them, not us.
