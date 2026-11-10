#!/usr/bin/env python3
"""Re-run exploratory H1--H4 on the released CSVs.

Algorithm adapted from the project's archived hypothesis_tests.py. A fixed seed
makes simulation outputs deterministic with the documented dependency versions.
"""
from pathlib import Path
import csv
import json
import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
RESULTS = ROOT / 'results'
RESULTS.mkdir(exist_ok=True)

def load(file):
    with (DATA / file).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

r1=load('run1_human_annotations.csv')
r2=load('run2_claude_annotations.csv')
held=load('heldout_matched.csv')
metrics={'correctness':('correctness_0_2','gpt_correctness_0_2'),'naturalness':('naturalness_1_3','gpt_naturalness_1_3'),'compliance':('instruction_compliance_0_1','gpt_instruction_compliance_0_1'),'severity':('error_severity_0_2','gpt_error_severity_0_2')}
rng=np.random.default_rng(20261109)

def pperm(x,n=5000):
    x=np.asarray(x,float)
    obs=abs(x.mean())
    signs=rng.choice([-1,1],size=(n,len(x)))
    sims=abs((signs*x).mean(axis=1))
    return (1+sum(sims>=obs-1e-12))/(n+1)

def boot_ci(x,n=5000):
    x=np.asarray(x,float)
    ind=rng.integers(0,len(x),(n,len(x)))
    return np.quantile(x[ind].mean(axis=1),[.025,.975]).tolist()

H1=[]
for run,data,ix in [('Run1_Human',r1,0),('Run2_Claude',r2,1)]:
    idx={(str(x['prompt_id']),str(x['model'])):x for x in data}
    ids=sorted(set(str(x['prompt_id']) for x in data))
    for metric,cols in metrics.items():
        diff=np.array([float(idx[(p,'DeepSeek')][cols[ix]])-float(idx[(p,'Qwen')][cols[ix]]) for p in ids])
        ci=boot_ci(diff)
        H1.append(dict(hypothesis='H1',dataset=run,metric=metric,n_pairs=len(diff),mean_diff_D_minus_Q=round(float(diff.mean()),4),ci95_low=round(ci[0],4),ci95_high=round(ci[1],4),p_permutation=round(pperm(diff),5),rank_biserial=(round(float((sum(diff>0)-sum(diff<0))/sum(diff!=0)),4) if sum(diff!=0) else 0),higher_D=int(sum(diff>0)),higher_Q=int(sum(diff<0)),ties=int(sum(diff==0))))
    for x,q in zip(H1[-4:],multipletests([a['p_permutation'] for a in H1[-4:]],method='holm')[1]):
        x['p_holm_4metrics']=round(float(q),5)

H2=[]
for run,data,ix in [('Run1_Human',r1,0),('Run2_Claude',r2,1)]:
    tasks=sorted(set(str(x['task']) for x in data))
    ids=sorted(set(str(x['prompt_id']) for x in data))
    idx={(str(x['prompt_id']),str(x['model'])):x for x in data}
    group=np.array([str(idx[(p,'Qwen')]['task']) for p in ids])
    for metric,cols in metrics.items():
        vals=np.array([np.mean([float(idx[(p,m)][cols[ix]]) for m in ['DeepSeek','Qwen']]) for p in ids])
        groups=[vals[group==t] for t in tasks]
        F=stats.f_oneway(*groups).statistic
        grand=vals.mean()
        ssb=sum(len(g)*(g.mean()-grand)**2 for g in groups)
        sst=sum((vals-grand)**2)
        eta=ssb/sst if sst else 0
        count=0
        for _ in range(2000):
            perm=rng.permutation(group)
            g=[vals[perm==t] for t in tasks]
            fp=stats.f_oneway(*g).statistic
            count+=fp>=F-1e-12
        H2.append(dict(hypothesis='H2',dataset=run,metric=metric,n_prompts=len(ids),F=round(float(F),4),eta_squared=round(float(eta),4),p_prompt_permutation=round((count+1)/2001,5),**{f'mean_{t}':round(float(groups[j].mean()),4) for j,t in enumerate(tasks)}))
    for x,q in zip(H2[-4:],multipletests([a['p_prompt_permutation'] for a in H2[-4:]],method='holm')[1]):
        x['p_holm_4metrics']=round(float(q),5)

H3=[]
for run,data,col in [('Run1_Human',r1,'error_type'),('Run2_Claude',r2,'gpt_error_type')]:
    ids=sorted(set(str(x['prompt_id']) for x in data))
    idx={(str(x['prompt_id']),str(x['model'])):x for x in data}
    tasks=sorted(set(str(x['task']) for x in data))
    labels=sorted(set(str(x[col]) for x in data))
    group=np.array([str(idx[(p,'Qwen')]['task']) for p in ids])
    vals=np.array([[labels.index(str(idx[(p,m)][col])) for m in ['DeepSeek','Qwen']] for p in ids])
    def chi(g):
        table=np.array([[np.sum(vals[g==t]==j) for j in range(len(labels))] for t in tasks])
        return stats.chi2_contingency(table,correction=False).statistic,table
    obs,tab=chi(group)
    count=0
    for _ in range(2000):
        val,_=chi(rng.permutation(group))
        count+=val>=obs-1e-12
    n=tab.sum()
    v=np.sqrt(obs/(n*min(tab.shape[0]-1,tab.shape[1]-1)))
    H3.append(dict(hypothesis='H3',dataset=run,n=300,n_categories=len(labels),chi_square=round(float(obs),4),cramers_v=round(float(v),4),p_cluster_permutation=round((count+1)/2001,5),note='Permutation shuffles task labels at prompt level; both models remain paired'))

H4=[]
for metric,h,g,weight in [('correctness','human_correctness','claude_correctness','quadratic'),('naturalness','human_naturalness','claude_naturalness','quadratic'),('compliance','human_compliance','claude_compliance',None),('error_type','human_error_type','claude_error_type',None)]:
    a=np.array([str(x[h]) for x in held])
    b=np.array([str(x[g]) for x in held])
    same=(a==b)
    k=cohen_kappa_score(a,b,weights=weight)
    bs=[]
    for _ in range(1000):
        ix=rng.integers(0,len(a),len(a))
        q=cohen_kappa_score(a[ix],b[ix],weights=weight)
        if np.isfinite(q):bs.append(q)
    ci=np.quantile(bs,[.025,.975]) if bs else [np.nan,np.nan]
    H4.append(dict(hypothesis='H4',metric=metric,n=len(a),exact_agreement=round(float(same.mean()),4),kappa=round(float(k),4),kappa_ci95_low=round(float(ci[0]),4),kappa_ci95_high=round(float(ci[1]),4),agreements=int(same.sum())))

pairs=[]
keys={'correctness':('human_correctness','claude_correctness'), 'naturalness':('human_naturalness','claude_naturalness'),'compliance':('human_compliance','claude_compliance'),'error_type':('human_error_type','claude_error_type')}
for i in range(len(H4)):
    for j in range(i+1,len(H4)):
        aa=np.array([str(x[keys[H4[i]['metric']][0]])==str(x[keys[H4[i]['metric']][1]]) for x in held])
        bb=np.array([str(x[keys[H4[j]['metric']][0]])==str(x[keys[H4[j]['metric']][1]]) for x in held])
        n10=int(np.sum(aa & ~bb));n01=int(np.sum(~aa & bb))
        p=stats.binomtest(min(n10,n01),n10+n01,.5).pvalue if n10+n01 else 1
        pairs.append(dict(hypothesis='H4',metric_A=H4[i]['metric'],metric_B=H4[j]['metric'],A_only_agrees=n10,B_only_agrees=n01,mcnemar_exact_p=round(float(p),5)))
for x,q in zip(pairs,multipletests([x['mcnemar_exact_p'] for x in pairs],method='holm')[1]):
    x['holm_p']=round(float(q),5)

output={'H1':H1,'H2':H2,'H3':H3,'H4':H4,'H4contrasts':pairs}
with (RESULTS/'hypothesis_results_reproduced.json').open('w',encoding='utf-8') as f:
    json.dump(output,f,ensure_ascii=False,indent=2)
print('Completed H1--H4; saved results/hypothesis_results_reproduced.json')
for k,items in output.items():
    print(f'  {k}: {len(items)} records')
