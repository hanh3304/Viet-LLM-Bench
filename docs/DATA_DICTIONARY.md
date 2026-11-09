# Data dictionary and annotation codebook

## Dataset keys and sizes

A prompt is identified by `prompt_id`. Each response is identified by `(prompt_id, model, run)`. There are 150 prompts, 600 responses, 300 Run 1 human judgments, 300 Run 2 Claude judgments and 40 matched human–Claude responses.

Models: `DeepSeek` and `Qwen`. Stored model IDs include `deepseek-chat` and `qwen-plus-character`, which do not independently verify underlying vendor snapshots.

Task labels: `Language_Data` (idioms, proverbs, culture, pragmatics), `Translation_Data` (general/domain translation), `Language_AI` (instruction-driven operations and generation).

## Files

- `prompts.csv`: prompt_id, task, subcategory, difficulty, linguistic_feature, prompt_text, reference_answer, evaluation_criteria, target_metric, secondary_metric, input_language, output_language, expected_output_type.
- `model_outputs.csv`: prompt_id, task, model, model_version, run, response, timestamp; historical Excel-serial timestamps require verification.
- `run1_human_annotations.csv`: per-case human correctness_0_2, naturalness_1_3, instruction_compliance_0_1, error_severity_0_2, error_type, supporting notes.
- `run2_claude_annotations.csv`: corresponding Claude labels prefixed `gpt_`, plus `judge_model`, held-out flags and some human reannotation fields. **The `gpt_` prefix is historical and does not identify the actual judge as GPT.**
- `heldout_matched.csv`: 40 side-by-side human and Claude labels for correctness, naturalness, compliance and error type.
- `review_flags.csv`: two `No_Error` examples with correctness below 2; labels were flagged, not silently rewritten.

## Scales

- Correctness: 0 incorrect, 1 partly correct, 2 correct.
- Naturalness: 1 unnatural, 2 acceptable, 3 natural.
- Instruction compliance: 0 violates a mandatory instruction, 1 complies.
- Error severity: 0 none, 1 minor, 2 major.
- Primary error type: `No_Error`, `Semantic_Error`, `Lexical_Error`, `Translation_Error`, `Cultural_Error`, `Pragmatic_Error`, `Register_Error`, `Instruction_Error`, `Terminology_Error`, `Hallucination`.

A response can be fluent but incorrect, or correct in content while disobeying instructions. The taxonomy allows only one **primary** error per response, even if multiple errors may exist. Examples returned unchanged when translation is explicitly required are generally classified as instruction failures under this rubric, barring contextual exceptions.

Agreement of two raters is not proof of the factual correctness of either rater.
