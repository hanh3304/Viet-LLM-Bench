# QC triage summary — 2026-11-10

The previous release identified 63 annotation compatibility warnings relative to the **strict automated-judge** score-to-error mapping. A second deterministic triage divided the cases into the following review queues.

| Source | P1: high | P2: medium | P3: low | Total |
|---|---:|---:|---:|---:|
| Run 1 human | 20 | 7 | 30 | 57 |
| Held-out human | 2 | 0 | 4 | 6 |
| **Total** | **22** | **7** | **34** | **63** |

Task distribution: `Language_AI` 30, `Language_Data` 20, `Translation_Data` 13. The reviewer queue is shuffled reproducibly with seed `20261110`; the separate coordinator audit map is sorted by urgency. Both refer to exactly 63 opaque review identifiers.

**What this means:** A strict rubric mismatch is a *triage signal*, not evidence of mislabeling. In particular, 34 low-priority records have `No_Error` but naturalness=2. The archived human guidelines have not yet been independently verified as identical to the automated-judge consistency rule. The 63 records were **not** relabeled, and the existing numerical findings remain those computed from archived labels.

## Supplementary held-out diagnostic

A descriptive, non-primary diagnostic calculates agreement after omitting the six flagged human held-out records. This is **not** a replacement estimate and cannot be interpreted as improvement in Judge quality, because the exclusion rule itself is based on human annotations.

| Dimension | Original 40: agreement | Original 40: kappa | Remaining 34: agreement | Remaining 34: kappa |
|---|---:|---:|---:|---:|
| Correctness | 70.00% | 0.4299 | 73.53% | 0.5204 |
| Naturalness | 70.00% | 0.5082 | 82.35% | 0.7135 |
| Instruction compliance | 92.50% | 0.8182 | 91.18% | 0.8046 |
| Primary error type | 67.50% | 0.3853 | 64.71% | 0.3938 |

The discrepancies are not confined to one judge metric; for example, removing flagged human annotations reduces the *error-type exact agreement* in this descriptive subset. Both samples are small; the table is a robustness warning rather than independent validation.

## Files

- `data/qc_blinded_review.csv`: blinded reviewer inputs and empty decision fields; no original ratings or model identity.
- `data/qc_audit_queue.csv`: coordinator mapping, original ratings, discrepancy categories and decision tracking.
- `data/qc_triage_summary.json`: machine-readable priority counts.
- `results/qc_heldout_sensitivity.json`: transparent descriptive diagnostic with scope warning.
- `scripts/prepare_adjudication.py`: reproducible queue creation (Python standard library).
- `scripts/qc_sensitivity.py`: descriptive diagnostic (scikit-learn).
- `VietLLMBench_Annotation_Review_v0.2.2.xlsx`: human-friendly review workbook with overview and drop-down fields.

This is a **private quality-control preparation**, not a completed independent reannotation. See `docs/ANNOTATION_ADJUDICATION_PROTOCOL.md`.

## Reporting choice (v0.2.3)

The primary preprint **retains all original annotations** and reports the 63 unresolved QC flags in its Limitations. The blinded review materials are preserved as optional documentation; no new human ratings, relabelled dataset, or corrected H1–H4 estimates are claimed. The n=34 exclusion is not a substitute for the pre-specified n=40 primary agreement analysis.
