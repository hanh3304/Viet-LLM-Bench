"""Human–Claude agreement on the original 40 held-out responses."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .workflow import blind_key


def _numeric(value):
    return int(str(value).strip())


def calculate_agreement(records, seed=20261109, boot_n=1000):
    """Pure in-memory metric calculation to enable tests without API access."""
    import numpy as np
    from sklearn.metrics import cohen_kappa_score, f1_score

    if not records:
        raise ValueError("No matched human–Claude cases")
    fields = [
        ("correctness", "human_re_correctness", "gpt_correctness_0_2", "quadratic"),
        ("naturalness", "human_re_naturalness", "gpt_naturalness_1_3", "quadratic"),
        ("compliance", "human_re_compliance", "gpt_instruction_compliance_0_1", None),
        ("error_type", "human_re_error_type", "gpt_error_type", None),
    ]
    rng = np.random.default_rng(seed)
    summary = []
    for name, human_col, judge_col, weight in fields:
        valid = [r for r in records if str(r.get(human_col, "")).strip()
                 and str(r.get(judge_col, "")).strip()]
        if len(valid) < 2:
            raise ValueError(f"Insufficient pairs for {name}")
        if name == "error_type":
            y = [r[human_col].strip() for r in valid]
            x = [r[judge_col].strip() for r in valid]
        else:
            y = [_numeric(r[human_col]) for r in valid]
            x = [_numeric(r[judge_col]) for r in valid]
        agree = sum(a == b for a, b in zip(y, x))
        kappa = cohen_kappa_score(y, x, weights=weight)
        bootstrap = []
        for _ in range(boot_n):
            ids = rng.integers(0, len(valid), len(valid))
            a = [y[i] for i in ids]
            b = [x[i] for i in ids]
            kb = cohen_kappa_score(a, b, weights=weight)
            if np.isfinite(kb):
                bootstrap.append(float(kb))
        lo, hi = np.quantile(bootstrap, [.025, .975]) if bootstrap else (float("nan"),) * 2
        summary.append({"dimension": name, "n": len(valid),
                        "agree_count": agree, "exact_agreement": round(agree / len(valid), 4),
                        "kappa": round(float(kappa), 4),
                        "kappa_ci_low": round(float(lo), 4),
                        "kappa_ci_high": round(float(hi), 4),
                        "macro_f1": round(float(f1_score(y, x, average="macro", zero_division=0)), 4)})
    return summary


def analyse(store, output: str | Path):
    _, judge_rows = store.read("run2")
    _, blind_rows = store.read("held_out_blind")
    if not blind_rows:
        # The public research release exports a 40-row joined table rather than
        # the original private blind-annotation worksheet.
        _, canonical = store.read("heldout_matched")
        if canonical:
            adapted = [{
                "human_re_correctness": r["human_correctness"],
                "gpt_correctness_0_2": r["claude_correctness"],
                "human_re_naturalness": r["human_naturalness"],
                "gpt_naturalness_1_3": r["claude_naturalness"],
                "human_re_compliance": r["human_compliance"],
                "gpt_instruction_compliance_0_1": r["claude_compliance"],
                "human_re_error_type": r["human_error_type"],
                "gpt_error_type": r["claude_error_type"],
            } for r in canonical]
            result = calculate_agreement(adapted)
            output = Path(output)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps({"n_heldout": len(adapted), "agreement": result},
                                         ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Saved agreement to {output}")
            return result
        raise ValueError("Missing held_out_blind.csv or heldout_matched.csv")
    by_key = {blind_key(r): r for r in judge_rows if r.get("is_held_out") == "1"}
    if len(by_key) != len(blind_rows):
        raise ValueError("Held-out keys are not one-to-one")
    matched = []
    for h in blind_rows:
        key = str(h.get("key", ""))
        j = by_key.get(key)
        if j is None:
            raise ValueError(f"Unmatched held-out key: {key}")
        matched.append({**j, **{x: h.get(x, "") for x in (
            "human_re_correctness", "human_re_naturalness", "human_re_compliance",
            "human_re_error_type", "human_re_notes")}})
    result = calculate_agreement(matched)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"n_heldout": len(matched), "agreement": result},
                                 ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved agreement to {output}")
    return result
