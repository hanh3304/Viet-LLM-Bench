"""Generation and judging workflows. A dry-run is the default."""

from __future__ import annotations

import json
import random
import time
import zlib
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .providers import JudgeClient, ProviderError, generate, get_generator
from .rubric import RUBRIC, validate_label

RUN2_COLUMNS = [
    "prompt_id", "task", "model", "model_version", "run", "response",
    "reference_answer", "evaluation_criteria", "target_metric",
    "gpt_correctness_0_2", "gpt_naturalness_1_3", "gpt_instruction_compliance_0_1",
    "gpt_error_type", "gpt_error_severity_0_2", "gpt_error_note",
    "gpt_evidence_span", "judge_model", "is_held_out",
    "human_re_correctness", "human_re_naturalness", "human_re_compliance",
    "human_re_error_type", "human_re_notes",
]
BLIND_COLUMNS = [
    "key", "task", "prompt_text", "reference_answer",
    "evaluation_criteria", "response", "human_re_correctness",
    "human_re_naturalness", "human_re_compliance", "human_re_error_type",
    "human_re_notes",
]
TASKS = ("Language_Data", "Translation_Data", "Language_AI")


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _key(row):
    return str(row["prompt_id"]), str(row["model"])


def blind_key(row):
    token = f"blind|{row['task']}|{row['prompt_id']}|{row['model']}"
    return "k" + f"{zlib.crc32(token.encode()):08x}"


def _ensure_unique(rows, columns, name):
    ids = [tuple(str(r.get(k, "")) for k in columns) for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Duplicate {columns!r} in {name}")


def _require_fields(columns, required, name):
    missing = set(required) - set(columns)
    if missing:
        raise ValueError(f"{name}: missing columns {sorted(missing)}")


def _flush_generation(store, tasks):
    if tasks:
        store.update_row_fields("MODEL_OUTPUTS", tasks)
        tasks.clear()


def generate_outputs(store, model: str, run: int | None, limit: int | None,
                     execute: bool, batch_size=10, temperature=0.3,
                     max_tokens=512):
    head, outputs = store.read("MODEL_OUTPUTS")
    p_head, prompts = store.read("PROMPT_BANK")
    _require_fields(head, ["prompt_id", "model", "run", "response", "model_version", "timestamp"], "MODEL_OUTPUTS")
    _require_fields(p_head, ["prompt_id", "prompt_text"], "PROMPT_BANK")
    _ensure_unique(outputs, ("prompt_id", "model", "run"), "MODEL_OUTPUTS")
    texts = {str(p["prompt_id"]): p["prompt_text"] for p in prompts}
    pending = [(i, r) for i, r in enumerate(outputs)
               if r["model"].strip().lower() == model.lower()
               and (run is None or r["run"].strip() == str(run))
               and not r["response"].strip()]
    if limit is not None:
        pending = pending[:limit]
    print(f"Generation: {model}; pending={len(pending)}; dry_run={not execute}")
    if not execute or not pending:
        return {"pending": len(pending), "written": 0, "failed": []}

    client, model_id = get_generator(model)
    changes, failures = [], []
    completed = 0
    for i, row in pending:
        prompt = texts.get(str(row["prompt_id"]))
        if not prompt:
            failures.append({"prompt_id": row["prompt_id"], "run": row["run"], "error": "prompt_missing"})
            continue
        try:
            result = generate(client, model_id, prompt, temperature, max_tokens)
        except ProviderError as exc:
            failures.append({"prompt_id": row["prompt_id"], "run": row["run"], "error": str(exc)[:200]})
            continue
        changes.append((i, {"response": result, "model_version": model_id,
                            "timestamp": utc_now()}))
        completed += 1
        if len(changes) >= batch_size:
            _flush_generation(store, changes)
    _flush_generation(store, changes)
    print(f"Generation complete: written={completed}, failures={len(failures)}")
    return {"pending": len(pending), "written": completed, "failed": failures}


def _calibration(run1, prompts, outputs, per_task=4, perfect_per_task=2, seed=42):
    """Build 12 deterministic historical few-shot examples without overwriting labels."""
    pmap = {str(r["prompt_id"]): r for r in prompts}
    omap = {(str(r["prompt_id"]), str(r["model"]), str(r["run"])): r for r in outputs}
    prepared = []
    for row in run1:
        pid = str(row["prompt_id"])
        model = str(row["model"])
        prompt = pmap.get(pid, {})
        output = omap.get((pid, model, "1"), {})
        record = dict(row)
        for col in ("task", "prompt_text", "reference_answer", "evaluation_criteria"):
            record[col] = record.get(col) or prompt.get(col, "")
        record["response"] = record.get("response") or output.get("response", "")
        if not record.get("prompt_text") or not record.get("response"):
            raise ValueError(f"Missing calibration text for {pid}/{model}")
        prepared.append(record)
    rng = random.Random(seed)
    examples = []
    for task in TASKS:
        rows = [r for r in prepared if r.get("task") == task]
        correct = [r for r in rows if r["error_type"] == "No_Error"]
        incorrect = [r for r in rows if r["error_type"] != "No_Error"]
        if len(correct) < perfect_per_task or len(incorrect) < per_task - perfect_per_task:
            raise ValueError(f"Insufficient Run 1 calibration samples for {task}")
        selected = rng.sample(correct, perfect_per_task)
        by_type = defaultdict(list)
        for row in incorrect:
            by_type[row["error_type"]].append(row)
        types = list(by_type)
        rng.shuffle(types)
        for label in types:
            if len(selected) >= per_task:
                break
            selected.append(rng.choice(by_type[label]))
        if len(selected) < per_task:
            eligible = [r for r in incorrect if r not in selected]
            selected.extend(rng.sample(eligible, per_task - len(selected)))
        examples.extend(selected)
    return examples


def select_heldout(run2_rows, exclude_prompt_ids, n=40, seed=42):
    """Stratify by task × model; exclude calibration prompt IDs."""
    if n < 1:
        raise ValueError("Held-out sample size must be positive")
    available = [r for r in run2_rows if str(r["prompt_id"]) not in exclude_prompt_ids]
    _ensure_unique(available, ("prompt_id", "model"), "Run 2")
    rng = random.Random(seed)
    cells = [(t, m) for t in TASKS for m in ("DeepSeek", "Qwen")]
    n_per_cell = n // len(cells)
    chosen = []
    for task, model in cells:
        cell = [r for r in available if r["task"] == task and r["model"] == model]
        if len(cell) < n_per_cell:
            raise ValueError(f"Not enough eligible held-out samples in {task}/{model}")
        chosen.extend(rng.sample(cell, n_per_cell))
    remaining = [r for r in available if r not in chosen]
    if n > len(chosen):
        chosen.extend(rng.sample(remaining, n - len(chosen)))
    return {_key(row) for row in chosen}


def _judge_context(row, example=False):
    # Encode response as JSON so untrusted content cannot redefine the task.
    fields = {"task": row.get("task", ""),
              "prompt": row.get("prompt_text", ""),
              "reference_answer": row.get("reference_answer", ""),
              "evaluation_criteria": row.get("evaluation_criteria", ""),
              "model_response": row.get("response", "")}
    if example:
        for key in ("correctness_0_2", "naturalness_1_3", "instruction_compliance_0_1",
                    "error_type", "error_severity_0_2", "evidence_span", "error_note"):
            fields[key] = row.get(key, "")
    return json.dumps(fields, ensure_ascii=False)


def _judge_system(examples):
    shuffled = list(examples)
    random.Random(42).shuffle(shuffled)
    return (RUBRIC + "\n\nCalibration examples with human labels:\n" +
            "\n".join(_judge_context(row, example=True) for row in shuffled))


def judge_outputs(store, limit: int | None, execute: bool, batch_size=10,
                  heldout_size=40, seed=42):
    p_head, prompts = store.read("PROMPT_BANK")
    o_head, outputs = store.read("MODEL_OUTPUTS")
    h_head, human = store.read("run1")
    _require_fields(p_head, ("prompt_id", "prompt_text", "task"), "PROMPT_BANK")
    _require_fields(o_head, ("prompt_id", "model", "model_version", "task", "run", "response"), "MODEL_OUTPUTS")
    _require_fields(h_head, ("prompt_id", "model", "error_type"), "run1")
    existing_header, existing = store.read("run2")
    if existing_header and existing_header != RUN2_COLUMNS:
        raise ValueError("run2 has a different schema. Make a backup; do not overwrite your existing annotations.")
    _ensure_unique(outputs, ("prompt_id", "model", "run"), "MODEL_OUTPUTS")
    _ensure_unique(existing, ("prompt_id", "model"), "run2")

    pmap = {str(r["prompt_id"]): r for r in prompts}
    candidates = []
    for row in outputs:
        if str(row["run"]) != "2":
            continue
        if not row["response"].strip() or row["response"].startswith("[ERROR:"):
            continue
        prompt = pmap.get(str(row["prompt_id"]))
        if prompt is None:
            raise ValueError(f"Prompt absent from PROMPT_BANK: {row['prompt_id']}")
        merged = {**row,
                  "prompt_text": prompt.get("prompt_text", ""),
                  "reference_answer": prompt.get("reference_answer", ""),
                  "evaluation_criteria": prompt.get("evaluation_criteria", ""),
                  "target_metric": prompt.get("target_metric", "")}
        candidates.append(merged)
    if len(candidates) < heldout_size:
        raise ValueError("Too few successful Run 2 responses for a held-out set")
    samples = _calibration(human, prompts, outputs, seed=seed)
    calib_ids = {str(x["prompt_id"]) for x in samples}
    existing_held = {_key(r) for r in existing if str(r.get("is_held_out", "")) == "1"}
    held = existing_held or select_heldout(candidates, calib_ids, heldout_size, seed)
    done = {_key(r) for r in existing if r.get("gpt_error_type")
            and str(r.get("gpt_error_note")) != "API Judge Timeout"}
    jobs = [r for r in candidates if _key(r) not in done]
    if limit is not None:
        jobs = jobs[:limit]
    print(f"Judge: candidates={len(candidates)} already_done={len(done)} pending={len(jobs)} dry_run={not execute}")
    print("Historical caveat: calibration comes from Run 1 of these same prompt IDs; held-out excludes those IDs.")
    if not execute:
        return {"pending": len(jobs), "written": 0, "failed": [], "heldout": len(held)}

    client = JudgeClient()
    system = _judge_system(samples)
    buffer, failures = [], []
    written = 0
    for row in jobs:
        try:
            result = validate_label(client.evaluate(system, _judge_context(row)))
        except (ProviderError, ValueError) as exc:
            failures.append({"prompt_id": row["prompt_id"], "model": row["model"],
                             "error": str(exc)[:200]})
            continue
        record = {"prompt_id": row["prompt_id"], "task": row["task"],
                  "model": row["model"], "model_version": row["model_version"],
                  "run": "2", "response": row["response"],
                  "reference_answer": row["reference_answer"],
                  "evaluation_criteria": row["evaluation_criteria"],
                  "target_metric": row["target_metric"],
                  "gpt_correctness_0_2": result["correctness_0_2"],
                  "gpt_naturalness_1_3": result["naturalness_1_3"],
                  "gpt_instruction_compliance_0_1": result["instruction_compliance_0_1"],
                  "gpt_error_type": result["error_type"],
                  "gpt_error_severity_0_2": result["error_severity_0_2"],
                  "gpt_error_note": result["error_note"],
                  "gpt_evidence_span": result["evidence_span"],
                  "judge_model": client.model,
                  "is_held_out": "1" if _key(row) in held else "0"}
        buffer.append(record)
        written += 1
        if len(buffer) >= batch_size:
            store.append("run2", buffer, RUN2_COLUMNS)
            buffer.clear()
    if buffer:
        store.append("run2", buffer, RUN2_COLUMNS)

    # Build a blind sheet only after held-out annotations exist.
    _, accumulated = store.read("run2")
    _, blind = store.read("held_out_blind")
    matched = [r for r in accumulated if _key(r) in held and r.get("gpt_error_type")]
    if not blind and len(matched) == len(held):
        blind_rows = []
        for row in matched:
            prompt = pmap[str(row["prompt_id"])]
            blind_rows.append({"key": blind_key(row), "task": row["task"],
                               "prompt_text": prompt["prompt_text"],
                               "reference_answer": prompt.get("reference_answer", ""),
                               "evaluation_criteria": prompt.get("evaluation_criteria", ""),
                               "response": row["response"]})
        random.Random(7).shuffle(blind_rows)
        store.append("held_out_blind", blind_rows, BLIND_COLUMNS)
    print(f"Judge complete: written={written}, failed={len(failures)}")
    return {"pending": len(jobs), "written": written, "failed": failures,
            "heldout": len(held)}
