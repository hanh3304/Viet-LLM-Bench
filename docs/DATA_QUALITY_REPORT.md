# Data quality and cleaning report — v0.2.1

## Sources and integrity

The authoritative upload was `data(2).xlsx` (SHA-256 listed in `data/SOURCE_SHA256.json`). Its earlier counterpart `data(1).xlsx` had identical prompt, model-response, Run 1 and Run 2 sheets across the relevant columns; **171 cells in the held-out sheet differed** (the earlier version lacked completed re-annotation data). Raw source Excel files are **not distributed** within the GitHub repository; the author should retain them securely for audit.

The cleaned files preserve the following primary keys: `prompt_id`; `(prompt_id, model, run)`; and held-out `sample_id` (an opaque CRC32-derived join key, not a cryptographic identity safeguard). There were **no duplicate keys** and no missing or mismatched prompt/model/run records. The Run 1/Run 2 response texts match the `model_outputs.csv` response text exactly. All 40 held-out cases were linked to Run 2 via the opaque key, task and exact response content.

## Automated validation outcomes

| Check | Result |
| --- | ---: |
| Prompts | 150 (50 per task) |
| Model outputs | 600 (150 per model/run) |
| Run 1 human records | 300 |
| Run 2 Claude records | 300 |
| Held-out human records | 40 |
| Matched and flagged held-out records | 40 |
| Duplicate/missing primary keys | 0 |
| Response text mismatches | 0 |
| Source placeholder occurrences normalized | 1,897 |
| Run 1 strict-rubric warnings | 57 |
| Held-out human strict-rubric warnings | 6 |
| Run 2 Claude strict-rubric warnings | 0 |
| Existing annotation scores changed | **0** |

### What was normalized

The string `1663` appeared as a placeholder rather than a meaningful value in seven specified columns: Run 2 `human_re_*` fields and `gpt_error_note`/`gpt_evidence_span`, plus held-out `human_re_notes`. Those 1,897 instances were changed to **empty/missing**, never to zero or to an inferred label. The full list of cell coordinates and changes is recorded in `data/cleaning_events.csv`.

Human annotations in the 40-row `held_out_human_blind.csv` were joined into previously blank `human_re_*` fields of `run2_claude_annotations.csv`, without modifying any Claude score. The one-to-one join uses the opaque key, verified exact response, matching task and the held-out indicator. The comparison table `heldout_matched.csv` includes scores from both sources.

### Flags requiring *manual*, blinded review

The strict rubric used by the automated judge pairs `No_Error` with correctness=2, naturalness=3, compliance=1 and severity=0. This strict definition is **not** satisfied by every human-labelled item. In Run 1, 57 *distinct* records require review: 55 have a mismatch between `No_Error` and the three primary scores, five have an error-severity mismatch, and these groups overlap. In the held-out human set, six more records have a strict `No_Error`/score mismatch. All 63 records are listed in `data/review_flags.csv` with their identifiers, scores and original labels.

**These are screening warnings, not verified incorrect annotations.** A human rater may reasonably use a more permissive definition of `No_Error` (e.g., semantic success with slightly unnatural phrasing). Correct interpretation requires consulting the instructions actually given to the human rater before scoring. We did not retroactively force the human data into the automated judge rubric, remove flagged cases from the analyses or improve agreement by relabeling.

### Statistical reproducibility

The six CSVs underlying the published exploratory H1–H4 analyses were used to rerun the archived analysis script. Every H1, H2, H3, H4 and H4 contrast record in the reproduced JSON exactly matched the reference JSON, including bootstrap confidence intervals (when the archived held-out ordering was preserved). **This is reproducibility of stored-label statistics, not reproducibility of original model generation or Claude judging**; API versions and decoding settings were not fully documented in the source workbook.

### Remaining risks and next steps

1. Disclose the 63 strict-rubric flags as a limitation without claiming they are confirmed errors. The archived scores and primary H1–H4 results are unchanged; independent adjudication and a second human reviewer are optional extensions rather than a condition of reporting these results.
2. Verify exact model versions and completion/truncation settings from authentic experiment logs if available. Excel serial timestamps have no independently verified timezone.
3. Clarify how the 12 calibration examples and 40 held-out examples were selected and whether prompt-ID overlap affected the automated judge.
4. Check source prompt/reference provenance and rights to redistribute verbatim responses; the regular-expression privacy scan found no obvious emails, Vietnamese phone numbers or common API-key formats, but manual review is still necessary.
5. Do not characterize a single human annotator as expert consensus, and do not interpret nonsignificant model differences as equivalence.
