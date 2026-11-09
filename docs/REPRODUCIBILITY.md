# Reproducibility

This repository is staged. **The CSV files must be uploaded into `data/` before the scripts can run.**

When data files are present, use Python 3.10+:

1. `python scripts/validate_data.py`
2. `python -m pip install -r requirements.txt`
3. `python scripts/reproduce_hypotheses.py`

Expected structural sizes: prompts=150, model outputs=600, Run 1 human=300, Run 2 Claude=300, matched=40, flags=2. The reproduction script uses fixed RNG seed 20261109 and writes `results/hypothesis_results_reproduced.json`.

Statistical reproduction is distinct from **response generation**: original inference prompts, exact sampling parameters and API snapshots were not fully established in the archived files.

`model_outputs.csv` originally stored timestamps as Excel serials, without independently validated timezone. The formerly held-out 40 examples are disclosed in the proposed dataset and should not be used as a fresh hidden test set.

No DOI, arXiv identifier or public-repository archival status is claimed at this stage.
