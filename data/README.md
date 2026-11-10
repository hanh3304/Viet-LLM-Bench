# Data release — v0.2.1

Seven scientific data tables, a 63-row review-flag table, a 1,897-change cleaning event log, a source fingerprint file and an analysis-ready Excel workbook are included.

| File | Record count | Purpose |
| --- | ---: | --- |
| `prompts.csv` | 150 | Original prompt bank with all fourteen source fields |
| `model_outputs.csv` | 600 | Verbatim stored Qwen/DeepSeek outputs |
| `run1_human_annotations.csv` | 300 | Human labels on Run 1 |
| `run2_claude_annotations.csv` | 300 | Claude labels on Run 2, 40 matched human ratings copied into blank fields |
| `heldout_human_blind.csv` | 40 | Source human re-annotations without model identity |
| `heldout_matched.csv` | 40 | Matched human–Claude labels with agreement indicators |
| `review_flags.csv` | 63 | Unresolved strict-rubric review warnings |
| `cleaning_events.csv` | 1,897 | Cell-level placeholder normalization log |
| `SOURCE_SHA256.json` | 1 | Fingerprint of source workbook(s) |
| `VietLLMBench_Cleaned_Data_v0.2.1.xlsx` | 10 sheets | Human-readable, formatted analysis-ready workbook |

All CSVs are UTF-8 with headers and quoted embedded newlines. Missing optional values are empty fields, not zero. **Annotations and model response text were not rewritten**. See `docs/DATA_QUALITY_REPORT.md` and `docs/DATA_DICTIONARY.md`.

These files are stored in a **Private** repository pending rights review and should not be assumed available under an open license.
