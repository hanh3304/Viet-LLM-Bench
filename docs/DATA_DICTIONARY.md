# Data dictionary

## Identifiers and experiment design

- `prompt_id`: stable unique prompt identifier, e.g. `LAN_001`.
- `model`: `Qwen` or `DeepSeek`; `model_version` stores the vendor/provider identifier recorded in the source workbook.
- `run`: 1 or 2. The original runs were annotated by **different raters**, so do not treat their means as directly comparable repeated measures.
- `task`: original category name (`Language_Data`, `Translation_Data`, `Language_AI`).
- Primary response key: `(prompt_id, model, run)`.
- `sample_id`/`key`: opaque held-out response key derived from task, prompt ID and model; use it to join human annotations back to Run 2. CRC32 is not a privacy guarantee.

## Files and expected rows

| File | Rows | Main columns |
| --- | ---: | --- |
| `prompts.csv` | 150 | `prompt_id,task,subcategory,difficulty,linguistic_feature,prompt_text,reference_answer,evaluation_criteria,target_metric,input_language,output_language,expected_output_type,secondary_metric,program_alignment` |
| `model_outputs.csv` | 600 | `prompt_id,task,model,model_version,run,response,timestamp` |
| `run1_human_annotations.csv` | 300 | Response identifiers, full answer/reference, `correctness_0_2,naturalness_1_3,instruction_compliance_0_1,error_type,error_severity_0_2,error_note,evidence_span` |
| `run2_claude_annotations.csv` | 300 | Corresponding `gpt_` metric fields, `judge_model,is_held_out,human_re_*` |
| `heldout_human_blind.csv` | 40 | `key,task,prompt_text,reference_answer,evaluation_criteria,response,human_re_correctness,human_re_naturalness,human_re_compliance,human_re_error_type,human_re_notes` |
| `heldout_matched.csv` | 40 | Blind key, model/prompt identity, responses, human/Claude labels, binary agreement indicators |
| `review_flags.csv` | 63 | `source,identifier,prompt_id,model,run,issue,score,error_type,action,status` |
| `cleaning_events.csv` | 1,897 | Source sheet, Excel row number, column, before/after values, reason |

## Score scales

| Dimension | Allowed values | Meaning |
| --- | --- | --- |
| correctness | 0, 1, 2 | Incorrect; partly correct; correct |
| naturalness | 1, 2, 3 | Unnatural; acceptable; natural |
| instruction compliance | 0, 1 | Non-compliant; compliant |
| error severity | 0, 1, 2 | No error; minor; major |
| primary error type | See labels below | One category per response, *not* multilabel |

Error type labels: `No_Error`, `Semantic_Error`, `Lexical_Error`, `Translation_Error`, `Cultural_Error`, `Pragmatic_Error`, `Register_Error`, `Terminology_Error`, `Instruction_Error`, `Hallucination`. The primary error categories were not necessarily equally used by human and Claude annotators. See `docs/DATA_QUALITY_REPORT.md` for annotation warnings.

**Naming caveat:** Historical column prefixes `gpt_` are retained so scripts and statistical results still work. The recorded Run 2 judge is **Claude** (`claude-sonnet-5-5`), not GPT. Renaming columns must be done as a separately versioned schema migration.

## Field semantics and provenance

- `response`: exact stored model text, **not** edited to fix spelling, false information or truncation.
- `reference_answer`: researcher-specified reference; it is an evaluation aid, not necessarily a unique acceptable answer.
- `evaluation_criteria`/`target_metric`/`secondary_metric`: intended per-prompt evaluation conditions.
- `difficulty`, `linguistic_feature`, `program_alignment`: prompt design metadata, not independently measured difficulty or peer-reviewed categories.
- `timestamp`: original Excel serial date/time from the workbook. The timezone is unverified; the string is intentionally preserved rather than converted into a false UTC timestamp.
- `is_held_out`: whether a Run 2 item belongs to the 40-row human validation subset (1=yes, 0=no).
- `human_re_*`: independently supplied human re-annotation; populated for 40 matched Run 2 examples, missing for 260 others.
- Empty notes: not necessarily no errors; empty notes may reflect unavailable/free-text annotation.

## Missing values and data safety

Source workbook placeholders `1663` in documented optional fields were normalized to empty CSV cells. No metric scores were imputed. CSVs are UTF-8 and contain embedded newlines within quoted responses. Preserve them with a standards-compliant CSV reader; do not split records by newline manually. Some raw text may be interpreted as a formula by spreadsheet applications if imported without treating text columns as text. No user-facing record is licensed for public reuse until the author approves redistribution terms.
