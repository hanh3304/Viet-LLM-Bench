# Changelog

## Documentation revision v0.2.3 — 2026-11-10

- Added explicit unresolved annotation-rubric consistency limitation to the English preprint (63 flags: 57 Run 1, six held-out).
- No archived annotation, dataset value or H1–H4 statistic was modified. The principal Human–Claude agreement remains based on all 40 matched cases.
- Updated PDF, source manuscript and release checklist; optional adjudication materials remain archived.
- Dataset version remains v0.2.1. This is a documentation/manuscript revision, not a new dataset release.
- GitHub remains private pending rights, provenance and final preprint review; no DOI or arXiv acceptance is claimed.

## v0.2.1 — 2026-11-10 (private research release candidate)

- Published all six original study/annotation tables as text-preserving UTF-8 CSVs, plus a separate source held-out human table.
- Removed 1,897 documented `1663` placeholders from optional fields and filled 40 verified human re-annotation matches into derived Run 2 labels.
- Preserved all original human and Claude metric scores and all 600 model responses.
- Added 63 *unresolved* strict-rubric compatibility flags (57 Run 1, six held-out human) without recoding.
- Added a 10-sheet styled data workbook, SHA-256 provenance, detailed cleaning log and data-quality report.
- Reproduced every archived H1–H4 and Human–Claude result exactly from the exported CSVs.
- Added repository validation/CI and manuscript data-quality addendum.
- Did not issue a Zenodo DOI, claim public archival or change repository visibility.

## v0.2.0 — refactored pipeline

Original modular generation/judging pipeline merged into `main`; historical scoring labels remain unchanged.
