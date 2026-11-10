# Mandatory public-release checklist

This document records actions that require the research author's own verification before switching the GitHub repository to Public or publishing a permanent Zenodo DOI.

- [ ] Review all 63 strict-rubric warnings and document the human coding rubric that was actually in force.
- [ ] Keep both original annotations and any manually adjudicated labels, versioned separately. Never silently recode scores to improve statistics.
- [ ] Check original prompt/reference provenance and permission to redistribute third-party model responses.
- [ ] Verify API provider, exact model versions, generation date, temperature, token budget, retry policy and possible truncation from logs (where available).
- [ ] Confirm actual selection procedure for the 12 calibration examples and 40 held-out examples, including any prompt-level reuse/leakage.
- [ ] Revisit the paper limitations and revise the manuscript to acknowledge the 63 QC warnings.
- [ ] Run `python scripts/validate_data.py` and reproduce all H1–H4 results from the exact GitHub commit to be archived.
- [ ] Manually inspect text for privacy concerns, copyrighted passages and sensitive administrative information.
- [ ] Decide and document licenses for original prompts/annotations, third-party responses, and analysis code separately.
- [ ] Confirm author name, contact/affiliation, ORCID (only if actually owned) and metadata with the researcher.
- [ ] Decide whether Zenodo will archive a GitHub Release (software/repository snapshot) or a separate Dataset record; avoid unmarked duplicate canonical DOIs.
- [ ] Once published, insert the *real* Zenodo DOI, arXiv ID and dated dataset version into paper and CITATION.cff.

**Current stage:** Private repository, v0.2.1 data-QC release candidate. No DOI has been assigned, and no arXiv upload is claimed by this repository.
