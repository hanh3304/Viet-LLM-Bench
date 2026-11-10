# Viet-LLM-Bench

**A task-oriented Vietnamese evaluation dataset for two Chinese-developed language models, with linguistic error annotations and human–Claude judge validation.**

**Release candidate:** `v0.2.1` | **Status:** exploratory research, not peer reviewed | **Repository:** private while licensing, provenance and manuscript checks remain open.

## Research at a glance

| Component | Records | Interpretation |
| --- | ---: | --- |
| Vietnamese prompts | 150 | 50 per task category |
| Model responses | 600 | 2 models × 2 runs × 150 prompts |
| Human labels (Run 1) | 300 | One human annotator |
| Claude labels (Run 2) | 300 | Stored identifier `claude-sonnet-5-5` |
| Human re-annotations of Run 2 | 40 | Matched, previously blinded set |
| Strict-rubric review warnings | 63 | 57 Run 1 + 6 held-out; **not automatically relabelled** |

Model identifiers in the source file: `deepseek-chat` and `qwen-plus-character`. Their exact model snapshots and API parameters cannot be independently reconstructed from the provided workbook.

Original task categories are preserved: `Language_Data` (Vietnamese idioms, cultural and pragmatic language), `Translation_Data` (translation and register-specific tasks), and `Language_AI` (instruction-following operations, information extraction and text generation).

## Repository contents

- [`data/`](data/) — seven CSV tables, source fingerprints, a detailed normalization log, a QC workbook and flags.
- [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) — fields, label scales and join keys.
- [`docs/DATA_QUALITY_REPORT.md`](docs/DATA_QUALITY_REPORT.md) — transparent audit, outstanding issues and non-destructive cleaning policy.
- [`scripts/`](scripts/) — structural tests, reproduction of H1–H4, reference-output comparison.
- [`results/`](results/) — full hypothesis-test tables and the reference/reproduced JSON.
- [`paper/`](paper/) — preprint draft, source and figures; review its data-quality addendum before submission.
- [`pipeline_v0_2/`](pipeline_v0_2/) — modular generation/judging utilities; separate from the archived experiments.
- [`docs/PUBLIC_RELEASE_REVIEW.md`](docs/PUBLIC_RELEASE_REVIEW.md) — mandatory tasks before public licensing, GitHub Release or Zenodo deposit.

## Reproduce the statistical analysis

Python 3.10+:

```bash
python scripts/validate_data.py
python -m pip install -r requirements.txt
python scripts/reproduce_hypotheses.py
python scripts/verify_reference_results.py
```

The validation and statistical scripts do not call paid model APIs or rewrite the source CSVs. The fixed-seed results were checked against the previously archived H1–H4 reference output. See [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md).

## Findings (exploratory)

1. Paired model differences were not statistically significant after Holm correction; this is **not** proof of equivalence.
2. Instruction compliance and error severity varied by task category, but prompt difficulty and task content may be confounded.
3. Error-type distribution was associated with task category in both Run 1 and Run 2.
4. On 40 matched cases, human–Claude exact agreement was 70.0% correctness, 70.0% naturalness, 92.5% compliance and 67.5% primary error category. This does not establish a human consensus gold standard.

## Quality-control and interpretation warning

**No human or Claude annotation score was silently altered.** Source workbook placeholders `1663` were converted to missing values in documented fields. In the released **derived** Run 2 CSV, the 40 independently matched human annotations were filled into previously blank `human_re_*` columns for convenience. The separate blind source and cleaning-events log are retained. The 63 rubric warnings are disclosed as an unresolved annotation-consistency limitation, not treated as confirmed errors or made a condition of the current exploratory analysis. They were **not excluded** when reproducing H1–H4.

Run 1 was scored by one human, whereas Run 2 was scored by Claude. Differences between runs therefore conflate response generation with evaluator effects. The old `gpt_` prefix is a historical column name; it is **not** evidence that GPT performed Run 2 scoring.

## Availability and citation

The repository must remain **Private** until the author checks personal information, prompt/reference provenance, model-output redistribution terms and appropriate licenses. There is **no DOI or arXiv identifier** associated with this staged snapshot. [`CITATION.cff`](CITATION.cff) contains provisional creator and version metadata.

The code and data do **not** automatically share one license; read [`docs/LICENSE_AND_RIGHTS.md`](docs/LICENSE_AND_RIGHTS.md). Do not treat this exploratory benchmark as a representative census of Vietnamese model performance.

## Annotation audit disclosure (QC supplement v0.2.2; interpretation updated v0.2.3)

A separate, **not yet adjudicated**, quality-control package is now available. It ranks 63 strict-rubric warnings into 22 high-, seven medium-, and 34 low-priority reviews. The review queue is retained for transparency and **optional** future independent reannotation; no reannotation is planned for the current preprint. See [`docs/ANNOTATION_ADJUDICATION_PROTOCOL.md`](docs/ANNOTATION_ADJUDICATION_PROTOCOL.md) and [`docs/QC_TRIAGE_SUMMARY.md`](docs/QC_TRIAGE_SUMMARY.md). The original 300 Human and 300 Claude records, 40 matched labels, and H1–H4 primary statistics are unchanged. The unresolved rubric differences are now described in the manuscript Limitations. This supplement does **not** constitute corrected labels, peer review, a public release or a Zenodo DOI.
