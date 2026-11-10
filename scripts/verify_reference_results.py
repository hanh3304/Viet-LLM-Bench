#!/usr/bin/env python3
"""Require exact equality to the archived stochastic-test snapshot (fixed seed)."""
import json
from pathlib import Path

result_dir=Path(__file__).resolve().parents[1]/'results'
with (result_dir/'hypothesis_results_reference.json').open(encoding='utf-8') as f:
    expected=json.load(f)
with (result_dir/'hypothesis_results_reproduced.json').open(encoding='utf-8') as f:
    actual=json.load(f)
for hypothesis in expected:
    if expected[hypothesis]!=actual.get(hypothesis):
        raise SystemExit(f'Reproduction differs for {hypothesis}; investigate before releasing')
print('PASS: all H1–H4 statistics exactly reproduce the archived reference')
