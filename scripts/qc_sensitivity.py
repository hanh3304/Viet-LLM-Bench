"""Descriptive-only diagnostic: held-out agreement with flagged human cases excluded.

This is not a corrected result and MUST NOT replace the primary preregistered/archived
sample of 40 cases. Exclusion is outcome-dependent and can bias agreement upwards.
"""
from __future__ import annotations
import csv
import json
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'

def load(name):
    with (DATA/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def calculate(records):
    from sklearn.metrics import cohen_kappa_score
    dimensions={
     'correctness':('human_correctness','claude_correctness','quadratic'),
     'naturalness':('human_naturalness','claude_naturalness','quadratic'),
     'compliance':('human_compliance','claude_compliance',None),
     'error_type':('human_error_type','claude_error_type',None),
    }
    result={}
    for metric,(human,model,weights) in dimensions.items():
        a=[str(r[human]) for r in records];b=[str(r[model]) for r in records]
        result[metric]={'n':len(records), 'exact_agreement':round(sum(x==y for x,y in zip(a,b))/len(records),4),
                        'kappa':round(float(cohen_kappa_score(a,b,weights=weights)),4)}
    return result


def main():
    flags=load('review_flags.csv')
    held=load('heldout_matched.csv')
    flagged={r['identifier'] for r in flags if r['source']=='HELDOUT_HUMAN'}
    clean=[r for r in held if r['sample_id'] not in flagged]
    assert len(held)==40 and len(clean)==34 and len(flagged)==6
    output={'description':'Unadjusted 40-case estimate and exploratory exclusion sensitivity only',
            'not_a_corrected_primary_result':True,
            'exclusion_is_conditioned_on_label_inconsistency':True,
            'caution':'Excluding cases for their labels can increase agreement mechanically; do not infer judge improvements.',
            'full_40':calculate(held), 'exclude_6_flagged_human':calculate(clean)}
    target=ROOT/'results'/'qc_heldout_sensitivity.json'
    target.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(output,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
