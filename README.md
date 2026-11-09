# Viet-LLM-Bench

**Vietnamese task-specific evaluation of DeepSeek and Qwen, including linguistic error analysis and a human–Claude judge-reliability study.**

**Status:** Private research repository, release candidate v0.1.0. Exploratory, not peer reviewed. Maintainer: Hai Anh Lai.

> **Upload status (2026-11-09):** Repository documentation and analysis scripts are being assembled first. The complete benchmark CSV/XLSX and manuscript PDF are supplied separately in the author's release bundle and **must not be assumed present in this repository** until uploaded and checked. Do not publish a Zenodo release/DOI or make this repository public without completing [the release review](docs/PUBLIC_RELEASE_REVIEW.md).

## Research design

| Component | Count | Qualification |
| --- | ---: | --- |
| Vietnamese prompts | 150 | 50 in each task category |
| Model outputs | 600 | 2 models × 2 generations × 150 prompts |
| Run 1 human annotations | 300 | One human annotator |
| Run 2 Claude annotations | 300 | Recorded judge identifier: `claude-sonnet-5-5` |
| Matched human–Claude evaluations | 40 | Run 2; disclosed after validation |

Original task labels are retained:
- **Language_Data:** idioms, proverbs, cultural and pragmatic expressions.
- **Translation_Data:** Vietnamese/Chinese translation and domain-specific registers.
- **Language_AI:** extraction, rewriting, generation and instruction-driven language tasks.

Data record identifiers include `deepseek-chat` and `qwen-plus-character`. Their exact historical API/model snapshots and sampling settings have not been independently established.

## Main exploratory findings

1. Paired DeepSeek–Qwen differences did not reach significance after Holm correction; absence of significance is **not proof of equivalence**.
2. Performance varied across task groups, notably compliance and error severity; these are associations, not causal effects.
3. Error-type distribution depended on task category (Cramér's V approximately .395 in human Run 1, .356 in Claude Run 2).
4. Exact human–Claude agreement on 40 matched responses: 70.0% correctness, 70.0% naturalness, 92.5% instruction compliance, 67.5% primary error type.

**Design caveat:** Run 1 was human-scored, and Run 2 Claude-scored. Do not interpret cross-run score differences as pure generation effects.

## Repository layout

- `data/`: CSV outputs, reference and annotation records **pending upload**; schema in [data dictionary](docs/DATA_DICTIONARY.md).
- `scripts/`: structural validation and H1–H4 analysis code.
- `results/`: statistical result snapshots **pending upload**.
- `paper/`: paper and figures **pending upload**.
- `docs/`: methodology, provenance, licensing and release documentation.
- `CITATION.cff`: provisional citation metadata without a DOI.

## How to reproduce after uploading the data

Requires Python 3.10 or later. From repository root:

1. `python scripts/validate_data.py`
2. `python -m pip install -r requirements.txt`
3. `python scripts/reproduce_hypotheses.py`

The statistical script reads **archived annotations**, not live model APIs; it does not regenerate the 600 answers or Claude judgments. See [reproducibility notes](docs/REPRODUCIBILITY.md).

## Data rights and public-release review

Do **not** assume original prompts, references, proprietary source texts or verbatim third-party model responses are authorized for redistribution. No dataset license is finalized. See [licenses and rights](docs/LICENSE_AND_RIGHTS.md) and the [release review checklist](docs/PUBLIC_RELEASE_REVIEW.md).

## Citation

The [citation metadata](CITATION.cff) names the author and current dataset version without inventing a Zenodo DOI, arXiv ID or journal acceptance. Cite a version-specific DOI **only after an actual Zenodo deposit**.

## Contact

Use GitHub Issues when the repository becomes public; no personal email is included.
