#!/usr/bin/env python3
"""Validate the released Viet-LLM-Bench CSVs without modifying them."""
from __future__ import annotations
import csv
from collections import Counter
from pathlib import Path
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / 'data'

def read(name):
    with (D / f'{name}.csv').open('r', newline='', encoding='utf-8-sig') as fh:
        return list(csv.DictReader(fh))

def fail(message):
    print('FAIL:', message)
    errors.append(message)

def unique(rows, fields, name):
    keys = [tuple(r.get(k, '') for k in fields) for r in rows]
    if len(set(keys)) != len(keys):
        fail(f'{name}: duplicate {fields}')
    return set(keys)

errors=[]
p=read('prompts'); o=read('model_outputs'); h=read('run1_human_annotations')
j=read('run2_claude_annotations'); b=read('heldout_human_blind'); m=read('heldout_matched'); q=read('review_flags')
expected={'prompts':150,'outputs':600,'human':300,'claude':300,'blind':40,'matched':40,'review_flags':63}
for label,records in zip(expected,(p,o,h,j,b,m,q)):
    if len(records)!=expected[label]:fail(f'{label}: expected {expected[label]}, got {len(records)}')
if Counter(r['task'] for r in p)!=Counter({'Language_AI':50,'Language_Data':50,'Translation_Data':50}):
    fail('Task counts differ from 50/50/50')
unique(p,('prompt_id',),'prompts')
valid_output_keys=unique(o,('prompt_id','model','run'),'outputs')
pid_task={r['prompt_id']:r['task'] for r in p}
expected_keys={(pid,model,run) for pid in pid_task for model in ('Qwen','DeepSeek') for run in ('1','2')}
if valid_output_keys != expected_keys:fail('Incomplete or unexpected model output keys')
if any(r['task']!=pid_task.get(r['prompt_id']) for r in o):fail('Output task mismatches')
output_index={(r['prompt_id'],r['model'],r['run']):r for r in o}
for name,rows,run in [('human',h,'1'),('claude',j,'2')]:
    keys=unique(rows,('prompt_id','model','run'),name)
    if keys!={k for k in expected_keys if k[2]==run}:fail(name+' annotation keys incomplete')
    if any(row['response']!=output_index[(row['prompt_id'],row['model'],row['run'])]['response'] for row in rows):
        fail(name+' response text changed')
    if any(row['task']!=pid_task.get(row['prompt_id']) for row in rows):fail(name+' task mismatch')
    prefix='' if run=='1' else 'gpt_'
    for row in rows:
        for col,allowed in [(prefix+'correctness_0_2',{'0','1','2'}),
                            (prefix+'naturalness_1_3',{'1','2','3'}),
                            (prefix+'instruction_compliance_0_1',{'0','1'}),
                            (prefix+'error_severity_0_2',{'0','1','2'})]:
            if row.get(col,'') not in allowed:fail(f'{name}: score outside rubric {col}')
if any(r.get('judge_model','')!='claude-sonnet-5-5' for r in j):fail('Unexpected judge identifier')
if sum(r['is_held_out']=='1' for r in j)!=40:fail('Run2 held-out flags !=40')
unique(b,('key',),'blind')
unique(m,('sample_id',),'matched')
jindex={(r['prompt_id'],r['model']):r for r in j}
bindex={r['key']:r for r in b}
for rec in m:
    key=rec['sample_id']; pid=rec['prompt_id']; model=rec['model']
    r=jindex.get((pid,model))
    if r is None or key not in bindex:fail('Unmatched heldout id '+key);continue
    digest='k'+format(zlib.crc32(f'blind|{rec["task"]}|{pid}|{model}'.encode()),'08x')
    if digest!=key:fail('Heldout opaque key mismatch '+key)
    if rec['response']!=r['response'] or rec['response']!=bindex[key]['response']:fail('Heldout response mismatch '+key)
    if r['is_held_out']!='1':fail('Missing held-out marker '+key)
    for label,src,dst in [('human_correctness','human_re_correctness','human_re_correctness'),
                          ('human_naturalness','human_re_naturalness','human_re_naturalness'),
                          ('human_compliance','human_re_compliance','human_re_compliance'),
                          ('human_error_type','human_re_error_type','human_re_error_type')]:
        if rec[label]!=r[dst] or rec[label]!=bindex[key][src]:fail('Human label mismatch '+key+' '+label)
if Counter(r['source'] for r in q)!=Counter({'RUN1_HUMAN':57,'HELDOUT_HUMAN':6}):
    fail('Manual review flag distribution unexpected')
print('PASS' if not errors else 'FAILED',
      f'prompts={len(p)} outputs={len(o)} human={len(h)} claude={len(j)} heldout={len(m)} review_flags={len(q)}')
sys.exit(1 if errors else 0)
