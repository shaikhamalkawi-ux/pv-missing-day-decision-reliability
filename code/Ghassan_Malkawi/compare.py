#!/usr/bin/env python3
"""Exact, conditional comparison of two independently replayed R82 batches."""
import json,sys,hashlib
from fractions import Fraction as F
from pathlib import Path
from verify_certificate import req, keys, unique, Invalid, rat
from verify_batch import replay
SCHEMA='R83-evidence-rerun-1.0'
SCOPE='Two internally consistent declared-domain reviews, not authenticated observations. Narrowing checks are conditional on unchanged cohort, capacities, months, source declarations and passed qualification gates. No causality, physical fault, cost saving or joint attainability claim.'
IDENTITY=['System','DC_kWp','Reference_month','Evaluation_month','Source']
BOUNDS=[('Reference_lower_kWh','Reference_upper_kWh'),('Evaluation_lower_kWh','Evaluation_upper_kWh')]
BINARY={'BELOW','NOT_BELOW'}
def subset(a,b):
    return all(F(a[l])>=F(b[l]) and (b[h]=='' or (a[h]!='' and F(a[h])<=F(b[h]))) for l,h in BOUNDS)
def admitted(b):return b['confirmation'] and all(r['Qualified']=='YES' for r in b['inputs'])
def monotone(wide,narrow):
    req(set(narrow['feasible_group_masks'])<=set(wide['feasible_group_masks']),'narrowing invariant: new feasible group')
    for w,n in zip(wide['results'],narrow['results']):
        if w['status'] in BINARY:req(n['status']==w['status'],'narrowing invariant: resolved decision changed')
        if w['status']!='HOLD':
            req(n['status']!='HOLD','narrowing invariant: valid reference became HOLD')
            x,y=w['review_bounds'],n['review_bounds'];wl,wu=rat(x['exact_lower_percent']),rat(x['exact_upper_percent']);nl,nu=rat(y['exact_lower_percent']),rat(y['exact_upper_percent'])
            req(nl>=wl and (wu is None or (nu is not None and nu<=wu)),'narrowing invariant: interval expanded')
def compare(a,b):
    replay(a);replay(b)
    identical=[{k:r[k] for k in IDENTITY} for r in a['inputs']]==[{k:r[k] for k in IDENTITY} for r in b['inputs']]
    if not identical:
        return dict(schema=SCHEMA,relation='NOT_COMPARABLE',conditional_nesting_verified=False,reason='Cohort/order, capacity, periods or source declaration differs. Review separately.',rows=[],counts=None,scope=SCOPE)
    ab=all(subset(y,x) for x,y in zip(a['inputs'],b['inputs']));ba=all(subset(x,y) for x,y in zip(a['inputs'],b['inputs']))
    relation='IDENTICAL' if ab and ba else 'NARROWED' if ab else 'WIDENED' if ba else 'MIXED_OR_SHIFTED'
    qualification=admitted(a) and admitted(b);gate_same=a['confirmation']==b['confirmation'] and [r['Qualified'] for r in a['inputs']]==[r['Qualified'] for r in b['inputs']]
    if not qualification:relation='GATE_CHANGED' if not gate_same else 'GATE_NOT_PASSED'
    nested=qualification and relation in ['IDENTICAL','NARROWED','WIDENED']
    if nested:monotone(b,a) if relation=='WIDENED' else monotone(a,b)
    if nested and relation=='IDENTICAL':monotone(b,a)
    rows=[];counts=dict.fromkeys(['RETAINED_BINARY','NEW_BINARY','LOST_BINARY','REVERSED_BINARY','STILL_OPEN','OPEN_STATE_CHANGED'],0)
    for x,y in zip(a['results'],b['results']):
        s,t=x['status'],y['status'];c=('RETAINED_BINARY' if s==t else 'REVERSED_BINARY') if s in BINARY and t in BINARY else 'NEW_BINARY' if t in BINARY else 'LOST_BINARY' if s in BINARY else 'STILL_OPEN' if s==t else 'OPEN_STATE_CHANGED';counts[c]+=1
        rows.append(dict(system=x['focus'],before=s,after=t,transition=c,before_bounds=x['review_bounds'],after_bounds=y['review_bounds'],next_actions=y['next_actions']))
    reason='Exact declared-domain inclusion and decision invariants checked.' if nested else 'Descriptive transitions only; no evidence-narrowing guarantee.'
    return dict(schema=SCHEMA,relation=relation,conditional_nesting_verified=nested,reason=reason,rows=rows,counts=counts,scope=SCOPE)
def read_file(p):
    p=Path(p);req(p.stat().st_size<=16*1024*1024,'file too large')
    def bad(x):raise Invalid('nonfinite constant')
    return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=bad)
def main():
    try:
        req(len(sys.argv) in [2,3],'Usage: compare.py before.json after.json OR compare.py comparison.json')
        if len(sys.argv)==3:out=compare(read_file(sys.argv[1]),read_file(sys.argv[2]))
        else:
            p=read_file(sys.argv[1]);keys(p,['before','after','comparison'],'comparison record');out=compare(p['before'],p['after']);req(json.dumps(out,sort_keys=True)==json.dumps(p['comparison'],sort_keys=True),'comparison mismatch')
        print(json.dumps({'status':'PASS','comparison':out,'source_truth_verified':False},ensure_ascii=False));return 0
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e)},ensure_ascii=True));return 1
if __name__=='__main__':sys.exit(main())
