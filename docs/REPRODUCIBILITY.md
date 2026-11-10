# Reproducing the archived statistical results

The released files contain a complete **analysis-ready** dataset and the scripts for tests H1–H4. Python >=3.10 and `requirements.txt` are required. No language-model API keys are required for this stage.

```sh
python scripts/validate_data.py
python -m pip install -r requirements.txt
python scripts/reproduce_hypotheses.py
python scripts/verify_reference_results.py
```

The first script checks row counts, unique keys, joins, response preservation, the held-out matching, score ranges and the documented review flags. The statistical script computes paired prompt-level model comparisons, prompt-level task permutation tests, clustered error-type association tests, and human–Claude agreement. The last script checks that all output records exactly match `results/hypothesis_results_reference.json`.

Monte Carlo permutations and bootstrap resampling use a documented fixed RNG seed. Reproduction requires retaining the archived ordering of `heldout_matched.csv`, as the exact bootstrap sample paths depend on row order. To remove this incidental dependency in future analyses, a new release should explicitly sort on stable identifiers *and generate a new reference result* rather than silently changing the current reference.

**Different scope:** These scripts reproduce **statistics from archived labels**, not original model API responses, exact model provider versions or Judge predictions. The experimental code in `pipeline_v0_2/` is a later refactor and is not proof that the historical 600 outputs can be regenerated verbatim.

The 63 strict-rubric QC flags remain in the dataset and in H1–H4 analyses. They are not automatically treated as wrong or deleted. Human–Claude metrics are agreement, not human-annotator consensus accuracy. A single 40-item human held-out set cannot independently validate every error type.
