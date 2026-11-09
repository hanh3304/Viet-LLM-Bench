#!/usr/bin/env python3
"""Validate structural integrity of the released CSVs (Python standard library)."""
from collections import Counter
from pathlib import Path
import csv
import sys

DATA = Path(__file__).resolve().parents[1] / "data"


def read(filename):
    with (DATA / filename).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


p = read("prompts.csv")
o = read("model_outputs.csv")
r1 = read("run1_human_annotations.csv")
r2 = read("run2_claude_annotations.csv")
h = read("heldout_matched.csv")
flags = read("review_flags.csv")
errors = []


def expect(ok, desc):
    if not ok:
        errors.append(desc)


expect(len(p) == 150, f"Expected 150 prompts, got {len(p)}")
expect(len(o) == 600, f"Expected 600 outputs, got {len(o)}")
expect(len(r1) == 300, f"Expected 300 human annotations, got {len(r1)}")
expect(len(r2) == 300, f"Expected 300 Claude annotations, got {len(r2)}")
expect(len(h) == 40, f"Expected 40 held-out matches, got {len(h)}")
expect(len(flags) == 2, f"Expected 2 review flags, got {len(flags)}")
expect(len({x["prompt_id"] for x in p}) == len(p), "Duplicate prompt IDs")
expect(
    Counter(x["task"] for x in p)
    == {"Language_AI": 50, "Language_Data": 50, "Translation_Data": 50},
    "Task counts are not 50/50/50",
)
key = lambda x: (x["prompt_id"], x["model"], x["run"])
keys = [key(x) for x in o]
expect(len(set(keys)) == len(keys), "Duplicate response keys")
expected = {
    (x["prompt_id"], model, run)
    for x in p
    for model in ("Qwen", "DeepSeek")
    for run in ("1", "2")
}
expect(set(keys) == expected, "Output keys incomplete/inconsistent")
prompt_task = {x["prompt_id"]: x["task"] for x in p}
for label, rows, run in (("run1", r1, "1"), ("run2", r2, "2")):
    rkeys = [key(x) for x in rows]
    expect(len(set(rkeys)) == len(rkeys), f"Duplicate annotation keys in {label}")
    expect(
        set(rkeys) == {x for x in expected if x[2] == run},
        f"Missing annotation keys in {label}",
    )
    expect(
        all(x["task"] == prompt_task.get(x["prompt_id"], "") for x in rows),
        f"Task mismatch in {label}",
    )
    for item in rows:
        for col, values in (
            (
                "correctness_0_2" if run == "1" else "gpt_correctness_0_2",
                {"0", "1", "2"},
            ),
            (
                "naturalness_1_3" if run == "1" else "gpt_naturalness_1_3",
                {"1", "2", "3"},
            ),
            (
                "instruction_compliance_0_1"
                if run == "1"
                else "gpt_instruction_compliance_0_1",
                {"0", "1"},
            ),
            (
                "error_severity_0_2" if run == "1" else "gpt_error_severity_0_2",
                {"0", "1", "2"},
            ),
        ):
            if str(item.get(col)) not in values:
                errors.append(f"{label}: bad {col} for {item['prompt_id']}/{item['model']}")
expect(len({x["sample_id"] for x in h}) == len(h), "Duplicate matched sample IDs")
expect(
    all((x["prompt_id"], x["model"], "2") in expected for x in h),
    "Matched response missing from outputs",
)
expect(all(x["judge_model"] for x in r2), "Missing judge model in Run 2")
if errors:
    print("DATA VALIDATION FAILED")
    for error in errors[:30]:
        print(" -", error)
    sys.exit(1)
print("DATA VALIDATION PASS")
print(
    f"prompts={len(p)}, outputs={len(o)}, human={len(r1)}, "
    f"claude={len(r2)}, matched={len(h)}, flags={len(flags)}"
)
