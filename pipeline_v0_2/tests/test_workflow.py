from __future__ import annotations

from pathlib import Path

import pytest

from vietllm_bench.storage import CsvStore
from vietllm_bench.rubric import validate_label
from vietllm_bench.workflow import generate_outputs, select_heldout, blind_key, RUN2_COLUMNS
from vietllm_bench.agreement import calculate_agreement


def test_csv_atomic_write_and_bom(tmp_path):
    store = CsvStore(tmp_path)
    store.save("PROMPT_BANK", ["prompt_id", "prompt_text"],
               [{"prompt_id": "LAN_001", "prompt_text": "Lạt mềm buộc chặt"}])
    assert (tmp_path / "PROMPT_BANK.csv").read_bytes().startswith(b"\xef\xbb\xbf")
    head, rows = store.read("PROMPT_BANK")
    assert rows[0]["prompt_text"] == "Lạt mềm buộc chặt"
    assert head == ["prompt_id", "prompt_text"]


def test_generation_dryrun_does_not_require_api_or_change_data(tmp_path):
    store = CsvStore(tmp_path)
    store.save("PROMPT_BANK", ["prompt_id", "prompt_text"],
               [{"prompt_id": "LAN_001", "prompt_text": "Xin chào"}])
    header = ["prompt_id", "model", "run", "response", "model_version", "timestamp"]
    store.save("MODEL_OUTPUTS", header, [
        {"prompt_id": "LAN_001", "model": "Qwen", "run": "2", "response": ""},
        {"prompt_id": "LAN_001", "model": "DeepSeek", "run": "2", "response": "already"},
    ])
    before = (tmp_path / "MODEL_OUTPUTS.csv").read_bytes()
    assert generate_outputs(store, "Qwen", 2, None, False)["pending"] == 1
    assert (tmp_path / "MODEL_OUTPUTS.csv").read_bytes() == before


def test_validate_labels_and_reject_inconsistent_values():
    good = {"correctness_0_2": 2, "naturalness_1_3": 3,
            "instruction_compliance_0_1": 1, "error_severity_0_2": 0,
            "error_type": "No_Error", "error_note": "", "evidence_span": ""}
    assert validate_label(good)["error_type"] == "No_Error"
    with pytest.raises(ValueError):
        validate_label({**good, "error_type": "Translation_Error"})
    with pytest.raises(ValueError):
        validate_label({**good, "correctness_0_2": "oops"})
    with pytest.raises(ValueError):
        validate_label({**good, "analysis": "internal"})


def test_heldout_selection_excludes_calibration_and_is_reproducible():
    rows = [
        {"prompt_id": f"{task}_{i:03d}", "task": task, "model": model}
        for task in ("Language_Data", "Translation_Data", "Language_AI")
        for i in range(25) for model in ("DeepSeek", "Qwen")
    ]
    exclude = {"Language_AI_000", "Translation_Data_000", "Language_Data_000"}
    selected = select_heldout(rows, exclude, n=40, seed=42)
    assert len(selected) == 40
    assert selected == select_heldout(rows, exclude, n=40, seed=42)
    assert all(pid not in exclude for pid, model in selected)
    assert len({blind_key(r) for r in rows}) == len(rows)


def test_agreement_synthetic_perfect_case():
    rows = []
    for i in range(40):
        x = i % 3
        rows.append({
            "human_re_correctness": str(x), "gpt_correctness_0_2": str(x),
            "human_re_naturalness": str(x + 1), "gpt_naturalness_1_3": str(x + 1),
            "human_re_compliance": str(i % 2),
            "gpt_instruction_compliance_0_1": str(i % 2),
            "human_re_error_type": "No_Error" if i % 2 else "Semantic_Error",
            "gpt_error_type": "No_Error" if i % 2 else "Semantic_Error",
        })
    summary = calculate_agreement(rows, boot_n=50)
    assert len(summary) == 4
    assert all(x["exact_agreement"] == 1.0 and x["kappa"] == 1.0 for x in summary)


def test_generation_failure_does_not_forge_response(tmp_path, monkeypatch):
    from vietllm_bench.providers import ProviderError
    from vietllm_bench import workflow

    store = CsvStore(tmp_path)
    store.save("PROMPT_BANK", ["prompt_id", "prompt_text"],
               [{"prompt_id": "001", "prompt_text": "dịch câu này"}])
    header = ["prompt_id", "model", "run", "response", "model_version", "timestamp"]
    store.save("MODEL_OUTPUTS", header, [
        {"prompt_id": "001", "model": "Qwen", "run": "2", "response": "", "model_version": ""}
    ])
    monkeypatch.setattr(workflow, "get_generator", lambda _: (object(), "test-model"))

    def fails(*args, **kwargs):
        raise ProviderError("API unavailable")

    monkeypatch.setattr(workflow, "generate", fails)
    result = workflow.generate_outputs(store, "Qwen", 2, None, execute=True)
    assert result["written"] == 0 and len(result["failed"]) == 1
    _, rows = store.read("MODEL_OUTPUTS")
    assert rows[0]["response"] == ""
    assert rows[0]["model_version"] == ""
