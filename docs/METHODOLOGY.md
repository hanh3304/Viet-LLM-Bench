# Methodology summary

This is an **exploratory**, independently prepared benchmark. There are 150 fixed Vietnamese-language prompts, 50 in each of three original task categories. Each prompt has two models and two response generations, yielding 600 outputs. Task categories were not randomly assigned, and prompts are not representative of all Vietnamese uses.

**Annotation design:** Run 1 contains 300 judgments from one human annotator. Run 2 contains 300 Claude-judge annotations. A set of 40 Run 2 examples received independent human reannotation to estimate human–Claude agreement. There is no independent second human rater.

**H1, model comparison:** Within-run differences between DeepSeek and Qwen on matched prompts, paired permutation tests and prompt-level bootstrap intervals, Holm correction within the four metric family.

**H2, task-level associations:** Average both model scores by prompt, compute between-category one-way F and eta squared, and evaluate p-values by permuting labels at the prompt level. Task characteristics and prompt difficulty are confounded.

**H3, error distribution:** Task × error-category chi-square statistic with prompt-cluster-aware label permutations, retaining the paired model responses within a cluster. Cramér's V is reported.

**H4, judge reliability:** Exact agreement; quadratic-weighted kappa for ordinal correctness/naturalness; nominal kappa for compliance/error type; bootstrap intervals; exact McNemar contrasts of agreement indicators with Holm correction.

**Limitations:** Post hoc questions, only two models, one primary human annotator, 40 matched reliability examples, variable label prevalences, task content confounding and unverified historical model settings. Run 1 versus Run 2 comparisons cannot separate judge differences from generation differences.

The scripts reproduce statistics from stored annotations, **not** the original API calls.
