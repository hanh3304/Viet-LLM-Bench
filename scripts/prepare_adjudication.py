"""Prepare blinded human-review worksheets without changing archived labels.

Run from the repository root:
    python scripts/prepare_adjudication.py

Uses only standard-library modules. Records are anonymized for the reviewer;
the separate audit map is for the coordinator and must not be shared during review.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'


def read(name: str) -> list[dict[str, str]]:
    with (DATA / name).open('r', encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write(path: Path, records: list[dict[str, str]], fields: list[str]) -> None:
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        out = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        out.writeheader()
        out.writerows(records)


def evaluate_flag(flag: dict[str, str]):
    c, n, comp, severity = flag['score'].split('/')
    tags = []
    if flag['error_type'] == 'No_Error':
        if c != '2': tags.append('correctness_below_2')
        if n != '3': tags.append('naturalness_below_3')
        if comp != '1': tags.append('compliance_below_1')
        if severity != 'NA' and severity != '0': tags.append('nonzero_severity_with_no_error')
    elif c == '2' and n == '3' and comp == '1':
        tags.append('perfect_scores_with_error_label')
    if not tags:
        raise ValueError(f"Flag has no identifiable rule violation: {flag}")
    priority = ('P1' if any(x in tags for x in (
        'correctness_below_2', 'compliance_below_1',
        'nonzero_severity_with_no_error', 'perfect_scores_with_error_label'))
        else 'P2' if n == '1' else 'P3')
    return priority, '; '.join(tags)


def main() -> None:
    flagged = read('review_flags.csv')
    prompts = {r['prompt_id']: r for r in read('prompts.csv')}
    run1 = {(r['prompt_id'], r['model']): r for r in read('run1_human_annotations.csv')}
    heldout = {(r['sample_id'], r['prompt_id'], r['model']): r for r in read('heldout_matched.csv')}
    if len(flagged) != 63:
        raise ValueError(f'Expected 63 archived quality warnings; found {len(flagged)}')

    audit_rows, blind_rows = [], []
    for flag in flagged:
        key = flag['prompt_id'], flag['model']
        if flag['source'] == 'RUN1_HUMAN':
            source = run1[key]
            historical_notes = source.get('error_note', '')
            source_key = f"R1:{flag['prompt_id']}:{flag['model']}"
        elif flag['source'] == 'HELDOUT_HUMAN':
            heldout_key = (flag['identifier'], flag['prompt_id'], flag['model'])
            source = heldout[heldout_key]
            historical_notes = source.get('human_notes', '')
            source_key = f"H:{flag['identifier']}:{flag['prompt_id']}:{flag['model']}"
        else:
            raise ValueError('Unknown source: ' + flag['source'])
        assert flag['prompt_id'] in prompts
        priority, reason = evaluate_flag(flag)
        review_id = 'QC-' + hashlib.sha256(source_key.encode()).hexdigest()[:10].upper()
        prompt = prompts[flag['prompt_id']]
        if flag['source'] == 'RUN1_HUMAN':
            assert source['response']
            assert source['task'] == prompt['task']
        else:
            assert source['response']
            assert source['task'] == prompt['task']
        score_parts = flag['score'].split('/')
        audit_rows.append({
            'review_id': review_id,
            'priority': priority,
            'source': flag['source'],
            'identifier': flag['identifier'],
            'prompt_id': flag['prompt_id'],
            'task': prompt['task'],
            'model': flag['model'],
            'run': flag['run'],
            'original_correctness': score_parts[0],
            'original_naturalness': score_parts[1],
            'original_compliance': score_parts[2],
            'original_severity': score_parts[3],
            'original_error_type': flag['error_type'],
            'quality_flag': reason,
            'historical_notes': historical_notes,
            'status': 'Not reviewed',
            'adjudication_decision': '',
            'reviewer_notes': '',
        })
        blind_rows.append({
            'review_id': review_id,
            'task': prompt['task'],
            'prompt_text': prompt['prompt_text'],
            'reference_answer': prompt['reference_answer'],
            'evaluation_criteria': prompt['evaluation_criteria'],
            'model_response': source['response'],
            'reviewer_correctness_0_2': '',
            'reviewer_naturalness_1_3': '',
            'reviewer_compliance_0_1': '',
            'reviewer_error_type': '',
            'reviewer_severity_0_2': '',
            'evidence_quote': '',
            'reviewer_explanation': '',
            'reviewer_initials': '',
            'review_date_yyyy_mm_dd': '',
        })
    assert len({r['review_id'] for r in audit_rows}) == 63
    order = {'P1': 0, 'P2': 1, 'P3': 2}
    audit_rows.sort(key=lambda r: (order[r['priority']], r['source'], r['prompt_id'], r['model']))
    random.Random(20261110).shuffle(blind_rows)
    audit_fields = list(audit_rows[0])
    blind_fields = list(blind_rows[0])
    write(DATA / 'qc_audit_queue.csv', audit_rows, audit_fields)
    write(DATA / 'qc_blinded_review.csv', blind_rows, blind_fields)

    breakdown = Counter((r['source'], r['priority']) for r in audit_rows)
    summary = {
        'version': '0.2.2',
        'n_flagged': 63,
        'original_labels_modified': 0,
        'by_priority': dict(Counter(r['priority'] for r in audit_rows)),
        'by_source': dict(Counter(r['source'] for r in audit_rows)),
        'by_task': dict(Counter(r['task'] for r in audit_rows)),
        'by_source_priority': {f'{k[0]}_{k[1]}': v for k, v in breakdown.items()},
        'triage_not_adjudication': True,
        'blind_review_seed': 20261110,
    }
    (DATA / 'qc_triage_summary.json').write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8'
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
