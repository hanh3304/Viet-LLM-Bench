# Data-quality addendum to the preprint draft

The manuscript was written before the current release's strict-rubric audit identified 63 human-label compatibility warnings, including 57 Run 1 annotations and six 40-item held-out re-annotations. These flags are **not proven coding mistakes**: the human annotation rubric may have differed from the stricter automated-judge consistency rule. No labels were changed, and all previously reported statistical test results were reproduced exactly. Nonetheless, the manuscript must disclose the warnings and their unresolved status, particularly when discussing categorical error associations, LLM-judge agreement and codebook limitations.

**Suggested insertion into the annotation methods/limitations:**

> A post hoc data-quality audit of the archived annotations identified 57 Run 1 cases and six held-out human re-annotations that did not satisfy the strict score-to-No_Error consistency condition implemented for the automated judge. These entries were retained without recoding because the historical human annotation instructions may have allowed acceptable responses with submaximal naturalness scores. The full list of flagged cases, original scores and a cell-level cleaning log are included in the data release. Our statistical results are reproducible with the archived labels, but conclusions about error categories and human–LLM agreement remain sensitive to the alignment of human and automated annotation rubrics. Future work should include independent blinded adjudication and sensitivity analyses rather than retrospective unreported relabelling.

Further methodological limitations are recorded in `docs/DATA_QUALITY_REPORT.md`. Never claim a DOI, peer review, full model snapshot reproducibility or a published Zenodo record until those actually exist.


**Disposition (documentation revision v0.2.3):** The author retains all original historical annotation labels. The 63 post hoc rubric-consistency flags are now disclosed as an unresolved limitation in the revised Section 7; the n=34 held-out exclusion remains descriptive and does not replace the n=40 primary result. No adjudication or retrospective correction is claimed.
