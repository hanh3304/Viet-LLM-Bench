# Viet-LLM-Bench v0.2.0 — research pipeline

This directory contains the refactored Python pipeline for Qwen/DeepSeek response generation, Claude-based annotation of Run 2, and human–judge agreement analysis.

## Status

- Historical dataset and existing human/Claude scores are not rewritten by this refactor.
- Legacy annotation columns beginning with gpt_ are retained for compatibility; the actual judge is stored in judge_model.
- Dry-run is the default: API calls occur only with the --execute flag.
- No API key, completed dataset, or generated response is included in this source tree.
- The code reconstructs the documented workflow; it is not a byte-identical record of the historical notebook.

## Environment

Use Python 3.10+ and run these commands from the pipeline_v0_2 directory:

    python -m pip install -r requirements-dev.txt
    python -m pytest -q

Expected input CSVs in a local data directory: PROMPT_BANK.csv, MODEL_OUTPUTS.csv, run1.csv, with optional run2.csv and held_out_blind.csv. Aliases from the prepared release (prompts.csv, model_outputs.csv, run1_human_annotations.csv, run2_claude_annotations.csv, heldout_matched.csv) are also supported.

## Run

Dry-run without provider calls or writes:

    python run_pipeline.py --local-dir ./data generate --model Qwen --run 2
    python run_pipeline.py --local-dir ./data judge

Run a 5-case sample ONLY after configuring credentials and backing up data:

    python run_pipeline.py --local-dir ./data generate --model DeepSeek --run 2 --limit 5 --execute
    python run_pipeline.py --local-dir ./data judge --limit 5 --execute

Evaluate existing annotations offline:

    python run_pipeline.py --local-dir ./data agreement --output ./results/agreement.json

## Credentials

Set environment variables or Colab Secrets. Do not commit keys. Consult .env.example for the variable names. Qwen uses DashScope, DeepSeek uses its official OpenAI-compatible endpoint, and judge supports an OpenAI-compatible proxy or Anthropic SDK. Set JUDGE_MODEL to the exact configured provider model name, no historical default is assumed.

## Research integrity

Run 1 was scored by a human and Run 2 by Claude; cross-run differences mix generation and rater effects. Twelve calibration examples were taken from Run 1; because prompts recur between runs, potential prompt-level overlap must be disclosed. The selected held-out set excludes calibration prompt IDs. Preserve the original dataset and methodology in any publication. See REFACTOR_NOTES.md.

Neither successful unit tests nor the reconstructed code prove that historic API calls can be rerun identically; model snapshots, provider endpoints and API parameters may change.
