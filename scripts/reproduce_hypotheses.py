#!/usr/bin/env python3
"""Re-run exploratory H1--H4 on the released CSVs.

Fixed seed and archived labels make statistical results reproducible within the
documented dependencies. This does NOT reproduce model generations or judging.
"""
from pathlib import Path
import csv
import json
import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)


def load(filename):
    with (DATA / filename).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


r1 = load("run1_human_annotations.csv")
r2 = load("run2_claude_annotations.csv")
held = load("heldout_matched.csv")
metrics = {
    "correctness": ("correctness_0_2", "gpt_correctness_0_2"),
    "naturalness": ("naturalness_1_3", "gpt_naturalness_1_3"),
    "compliance": ("instruction_compliance_0_1", "gpt_instruction_compliance_0_1"),
    "severity": ("error_severity_0_2", "gpt_error_severity_0_2"),
}
rng = np.random.default_rng(20261109)


def pperm(x, n=5000):
    x = np.asarray(x, float)
    obs = abs(x.mean())
    signs = rng.choice([-1, 1], size=(n, len(x)))
    sims = abs((signs * x).mean(axis=1))
    return (1 + sum(sims >= obs - 1e-12)) / (n + 1)


def boot_ci(x, n=5000):
    x = np.asarray(x, float)
    indices = rng.integers(0, len(x), (n, len(x)))
    return np.quantile(x[indices].mean(axis=1), [.025, .975]).tolist()


H1 = []
for run, data, ix in [("Run1_Human", r1, 0), ("Run2_Claude", r2, 1)]:
    indexed = {(str(x["prompt_id"]), str(x["model"])): x for x in data}
    ids = sorted(set(str(x["prompt_id"]) for x in data))
    for metric, cols in metrics.items():
        differences = np.array([
            float(indexed[(p, "DeepSeek")][cols[ix]]) -
            float(indexed[(p, "Qwen")][cols[ix]]) for p in ids
        ])
        ci = boot_ci(differences)
        H1.append(dict(
            hypothesis="H1", dataset=run, metric=metric, n_pairs=len(differences),
            mean_diff_D_minus_Q=round(float(differences.mean()), 4),
            ci95_low=round(ci[0], 4), ci95_high=round(ci[1], 4),
            p_permutation=round(pperm(differences), 5),
            rank_biserial=(
                round(float((sum(differences > 0) - sum(differences < 0)) /
                            sum(differences != 0)), 4)
                if sum(differences != 0) else 0
            ),
            higher_D=int(sum(differences > 0)),
            higher_Q=int(sum(differences < 0)),
            ties=int(sum(differences == 0))
        ))
    for result, adj in zip(
        H1[-4:],
        multipletests([x["p_permutation"] for x in H1[-4:]], method="holm")[1]
    ):
        result["p_holm_4metrics"] = round(float(adj), 5)

H2 = []
for run, data, ix in [("Run1_Human", r1, 0), ("Run2_Claude", r2, 1)]:
    tasks = sorted(set(str(x["task"]) for x in data))
    ids = sorted(set(str(x["prompt_id"]) for x in data))
    indexed = {(str(x["prompt_id"]), str(x["model"])): x for x in data}
    group = np.array([str(indexed[(p, "Qwen")]["task"]) for p in ids])
    for metric, cols in metrics.items():
        values = np.array([
            np.mean([float(indexed[(p, m)][cols[ix]])
                     for m in ["DeepSeek", "Qwen"]])
            for p in ids
        ])
        groups = [values[group == task] for task in tasks]
        F = stats.f_oneway(*groups).statistic
        overall = values.mean()
        between = sum(len(g) * (g.mean() - overall) ** 2 for g in groups)
        total = sum((values - overall) ** 2)
        eta = between / total if total else 0
        count = 0
        for _ in range(2000):
            shuffled = rng.permutation(group)
            permuted = [values[shuffled == task] for task in tasks]
            fp = stats.f_oneway(*permuted).statistic
            count += fp >= F - 1e-12
        H2.append(dict(
            hypothesis="H2", dataset=run, metric=metric,
            n_prompts=len(ids), F=round(float(F), 4),
            eta_squared=round(float(eta), 4),
            p_prompt_permutation=round((count + 1) / 2001, 5),
            **{f"mean_{t}": round(float(g.mean()), 4)
               for t, g in zip(tasks, groups)}
        ))
    for result, adj in zip(
        H2[-4:],
        multipletests([x["p_prompt_permutation"] for x in H2[-4:]],
                     method="holm")[1]
    ):
        result["p_holm_4metrics"] = round(float(adj), 5)

H3 = []
for run, data, col in [
    ("Run1_Human", r1, "error_type"),
    ("Run2_Claude", r2, "gpt_error_type"),
]:
    ids = sorted(set(str(x["prompt_id"]) for x in data))
    indexed = {(str(x["prompt_id"]), str(x["model"])): x for x in data}
    tasks = sorted(set(str(x["task"]) for x in data))
    labels = sorted(set(str(x[col]) for x in data))
    group = np.array([str(indexed[(p, "Qwen")]["task"]) for p in ids])
    values = np.array([
        [labels.index(str(indexed[(p, m)][col]))
         for m in ["DeepSeek", "Qwen"]]
        for p in ids
    ])

    def chi(grouping):
        table = np.array([
            [np.sum(values[grouping == task] == j)
             for j in range(len(labels))]
            for task in tasks
        ])
        return stats.chi2_contingency(table, correction=False).statistic, table

    obs, table = chi(group)
    count = 0
    for _ in range(2000):
        val, _ = chi(rng.permutation(group))
        count += val >= obs - 1e-12
    n = table.sum()
    v = np.sqrt(obs / (n * min(table.shape[0] - 1, table.shape[1] - 1)))
    H3.append(dict(
        hypothesis="H3", dataset=run, n=300,
        n_categories=len(labels),
        chi_square=round(float(obs), 4),
        cramers_v=round(float(v), 4),
        p_cluster_permutation=round((count + 1) / 2001, 5),
        note="Permutation shuffles task labels at prompt level; both models remain paired"
    ))

H4 = []
for metric, h, g, weight in [
    ("correctness", "human_correctness", "claude_correctness", "quadratic"),
    ("naturalness", "human_naturalness", "claude_naturalness", "quadratic"),
    ("compliance", "human_compliance", "claude_compliance", None),
    ("error_type", "human_error_type", "claude_error_type", None),
]:
    human = np.array([str(x[h]) for x in held])
    judge = np.array([str(x[g]) for x in held])
    same = human == judge
    kappa = cohen_kappa_score(human, judge, weights=weight)
    boot = []
    for _ in range(1000):
        indices = rng.integers(0, len(human), len(human))
        kb = cohen_kappa_score(
            human[indices], judge[indices], weights=weight)
        if np.isfinite(kb):
            boot.append(kb)
    ci = np.quantile(boot, [.025, .975]) if boot else [np.nan, np.nan]
    H4.append(dict(
        hypothesis="H4", metric=metric, n=len(human),
        exact_agreement=round(float(same.mean()), 4),
        kappa=round(float(kappa), 4),
        kappa_ci95_low=round(float(ci[0]), 4),
        kappa_ci95_high=round(float(ci[1]), 4),
        agreements=int(same.sum())
    ))

pairs = []
keys = {
    "correctness": ("human_correctness", "claude_correctness"),
    "naturalness": ("human_naturalness", "claude_naturalness"),
    "compliance": ("human_compliance", "claude_compliance"),
    "error_type": ("human_error_type", "claude_error_type"),
}
for i in range(len(H4)):
    for j in range(i + 1, len(H4)):
        a = np.array([
            str(x[keys[H4[i]["metric"]][0]]) ==
            str(x[keys[H4[i]["metric"]][1]]) for x in held
        ])
        b = np.array([
            str(x[keys[H4[j]["metric"]][0]]) ==
            str(x[keys[H4[j]["metric"]][1]]) for x in held
        ])
        n10 = int(np.sum(a & ~b))
        n01 = int(np.sum(~a & b))
        p = (stats.binomtest(min(n10, n01), n10 + n01, .5).pvalue
             if n10 + n01 else 1)
        pairs.append(dict(
            hypothesis="H4",
            metric_A=H4[i]["metric"], metric_B=H4[j]["metric"],
            A_only_agrees=n10, B_only_agrees=n01,
            mcnemar_exact_p=round(float(p), 5)
        ))
for result, adj in zip(
    pairs,
    multipletests([x["mcnemar_exact_p"] for x in pairs],
                 method="holm")[1]
):
    result["holm_p"] = round(float(adj), 5)

output = {"H1": H1, "H2": H2, "H3": H3, "H4": H4, "H4contrasts": pairs}
with (RESULTS / "hypothesis_results_reproduced.json").open(
    "w", encoding="utf-8"
) as handle:
    json.dump(output, handle, ensure_ascii=False, indent=2)

print("Completed H1--H4; saved results/hypothesis_results_reproduced.json")
for name, items in output.items():
    print(f"  {name}: {len(items)} records")
