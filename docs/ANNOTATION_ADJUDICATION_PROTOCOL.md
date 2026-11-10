# Annotation review and adjudication protocol (v0.2.2)

**Study:** Viet-LLM-Bench  
**Scope:** 57 human annotations from Run 1 and 6 held-out human reannotations; 63 flagged records.  
**Status:** *Unresolved quality-control flags, not adjudicated errors; optional future protocol, not currently being executed.*  
**Reference dataset:** v0.2.1 (unmodified).  
**Priority split:** 22 P1, 7 P2, 34 P3.

## Why this review is necessary

The archived automated-judge instructions implement a strict mapping: `No_Error` only when correctness=2, naturalness=3, compliance=1 and severity=0. Some historical human annotations use `No_Error` with lower component scores, and a small number have other score/label mismatches. The available materials do not establish that the human annotator was originally instructed to apply the same strict mapping. We therefore cannot assume that these human labels are mistakes, and we cannot silently impose the model-judge rubric on the human labels retrospectively.

## Blinding and roles

1. **Coordinator** prepares the review files, preserves all originals, and keeps `data/qc_audit_queue.csv` out of sight of the independent reviewer during their initial pass.
2. **Reviewer** receives only `data/qc_blinded_review.csv` or the `Blind_Review` worksheet. This contains the prompt, reference answer, task criteria, model response and opaque `review_id`. It does **not** disclose the model name, historical score or Claude score.
3. The reviewer supplies scores on the original 0–2 correctness, 1–3 naturalness, 0–1 compliance, 0–2 severity scales; selects one primary error label; and quotes a relevant phrase when applicable. If the original human instructions are unavailable, mark the rubric ambiguity explicitly in the explanation.
4. **Coordinator** joins the reviewer scores to `Audit_Map` on `review_id`, checks disagreements, and records one of `Retain original`, `Amend in derived version`, `Uncertain` or `Needs second review` along with supporting evidence.
5. When a second independent reviewer is available, disagreements should be adjudicated only after both initial ratings are frozen. A second reviewer is *recommended*, not presumed to exist.

**Do not** ask the same LLM Judge to determine whether a human label is correct and then claim this as independent human validation. Model-generated recommendations, if used, must remain clearly marked as suggestions rather than adjudications.

## Priorities and decision principles

- **P1 (22):** lower-than-maximal correctness, compliance mismatch, nonzero severity paired with `No_Error`, or a fully maximal score paired with another error label. Review these first.
- **P2 (7):** `No_Error` with naturalness=1 and no other P1 trigger. A serious fluency issue may have been overlooked.
- **P3 (34):** `No_Error` with naturalness=2 and no other P1/P2 trigger. This may represent a legitimate human rubric that treats acceptable but slightly unnatural language as no substantive error.

A score disagreement does not by itself justify an error-type change. For example, a correct but stylistically imperfect answer can be correctness=2 and naturalness=2, depending on the *historical* definition of `No_Error`. Preserve the distinction between a response-quality score and an error taxonomy label where the historical rubric permits it.

## Reviewer instructions

- Review full prompt and full response, rather than snippets or preselected error spans.
- Apply task-specific criteria given in the source CSV and note uncertainty about incomplete references.
- For translation prompts, differentiate failure to translate (`Instruction_Error`) from incorrect attempted translation (`Translation_Error`) under the current judge rubric, while recording if the old human rubric differed.
- Do not consult the previous human score, Claude score, model identity or another reviewer before completing the initial ratings.
- If a source quotation, citation or domain claim cannot be validated from the provided materials, mark this for verification rather than guessing.
- Preserve the original response text and do not alter model outputs, prompts or reference answers in place.

## Data versioning and analytical handling

- **Primary analysis:** continue to report all 300 archived Run 1 human labels and all 40 archived held-out pairs as the original results.
- **QC output:** retain the 63 issues and reviewer decisions as a *separate* audit dataset. Any accepted corrections belong in a new explicitly versioned derivative file, with `review_id`, old/new values, reason and reviewer metadata.
- **Sensitivity:** `results/qc_heldout_sensitivity.json` reports a diagnostic that omits six flagged held-out human cases. This is not a corrected analysis because selection was based on the observed labels and is therefore susceptible to bias.
- The manuscript must disclose unresolved discrepancies and distinguish human coding from LLM judging. Do not claim independent inter-human reliability unless independently obtained.

## Reporting decision (documentation revision v0.2.3)

The author has chosen **not** to retrospectively adjudicate or modify these 63 records for the current exploratory preprint. They are documented as unresolved rubric-consistency limitations in Section 7 of the manuscript. This protocol remains available for a separate future study, not a required release gate. Do not describe these flags as resolved, change the archived scores, or reissue corrected H1–H4 statistics. Any future public release still requires privacy, provenance, redistribution-rights and manuscript checks independent of this optional annotation review.
