#!/usr/bin/env python3
"""Exact conditional recovery with deterministic bounded additive reading error.
All arithmetic uses Fraction. Budget <=2, fixed reference groups.
"""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import sys,json,hashlib
from budget_plan import (C,BINARY,ResourceHold,limit,req,q,plus,mul,constant,total,compress,lines,witnesses,classify,inside,MAX_GROUPS,MAX_POINTS_ACTION,MAX_POINTS_PLAN)
from verify_certificate import read,enc
from verify_batch import replay

SCHEMA='R86-bounded-reading-error-plan-1.0'
SCOPE='At most two evaluation-month readings; per-system absolute error radius = declared normalized radius (kWh/kWp) times capacity. Nonnegative finite reading center compatible with original interval; intersect original interval with closed reading band. Fixed Cartesian independent bounds, reference membership, identity, source and qualification. All guarantees conditional; no metrology, probability, actual availability, cost or field claim.'

def pieces(l,u,d):
    """Closed subintervals of all nonnegative compatible reading centers.
    The affine clipped endpoints agree on shared boundaries."""
    a=max(F(0),l-d);b=None if u is None else u+d
    cuts=sorted({a}|({b} if b is not None else set())|{v for v in [l+d]+([] if u is None else [u-d]) if a<=v and (b is None or v<=b)})
    if len(cuts)==1 and b is not None:return [(a,b)]
    return list(zip(cuts,cuts[1:]))+([(cuts[-1],None)] if b is None else [])

def clipped(rows,sel,x,radius):
    r=[list(v) for v in rows]
    for i,z in zip(sel,x):
        l=F(r[i][4]);u=q(r[i][5]);d=F(r[i][1])*radius
        a=max(l,z-d);b=z+d if u is None else min(u,z+d)
        req(z>=0 and a<=b,'incompatible reading');r[i][4]=str(a);r[i][5]=str(b)
    return r

def rules_on_piece(rows,groups,sel,box,radius):
    dim=len(sel);caps=[F(r[1]) for r in rows];lo=[];hi=[]
    for i,r in enumerate(rows):
        a=F(r[4]);b=q(r[5]);cap=caps[i]
        if i not in sel:
            lo.append(constant(a/cap,dim));hi.append(None if b is None else constant(b/cap,dim));continue
        j=sel.index(i);l,u=box[j];z=l+1 if u is None else (l+u)/2;d=cap*radius
        # At breakpoint equality either affine form is valid on the singleton.
        def affine(offset):
            t=list(constant(offset/cap,dim));t[j+1]=1/cap;return tuple(t)
        lo.append(constant(a/cap,dim) if z-d<=a else affine(-d))
        hi.append(constant(b/cap,dim) if b is not None and z+d>=b else affine(d))
    rules=[]
    for f in range(len(rows)):
        pos=[];below=[];notbelow=[]
        for g in groups:
            p=[i for i in g if i!=f];k=len(p)
            if not k:pos.append(constant(0,dim));continue
            L=total([lo[i] for i in p],dim);U=total([hi[i] for i in p],dim)
            pos.append(L)
            below.append(None if hi[f] is None else plus(mul(L,C/k),mul(hi[f],-1)))
            notbelow.append(None if U is None else plus(lo[f],mul(U,-C/k)))
        P=compress(pos,True)
        rules.append((None,None,None) if P is None else (P,compress(below,True),compress(notbelow,False)))
    return rules

def status_direct(rows,groups):
    # Independent direct interval formulas, no affine construction or compression.
    lo=[F(r[4])/F(r[1]) for r in rows];hi=[None if r[5]=='' else F(r[5])/F(r[1]) for r in rows];out=[]
    for f in range(len(rows)):
        peers=[[i for i in g if i!=f] for g in groups]
        if any(not p or sum(lo[i] for i in p)==0 for p in peers):out.append('HOLD');continue
        low=min(sum(lo[i] for i in p)/len(p) for p in peers)
        highs=[None if any(hi[i] is None for i in p) else sum(hi[i] for i in p)/len(p) for p in peers]
        high=None if None in highs else max(highs)
        out.append('BELOW' if hi[f] is not None and hi[f]<C*low else 'NOT_BELOW' if high is not None and lo[f]>=C*high else 'UNRESOLVED')
    return out

def action(rows,groups,base,sel,radius,check=None):
    segs=[pieces(F(rows[i][4]),q(rows[i][5]),F(rows[i][1])*radius) for i in sel]
    ids=[r[0] for r in rows];obs={};n=0;boxes=0
    for box in product(*segs):
        boxes+=1;rules=rules_on_piece(rows,groups,sel,box,radius);L=lines(rules)
        for x in witnesses(L,box):
            s=tuple(classify(rules,x));n+=1;limit(n<=MAX_POINTS_ACTION,'per-action sample limit across pieces')
            req(all(a not in BINARY or a==b for a,b in zip(base,s)),'binary lost under refinement')
            req(all(a=='HOLD' or b!='HOLD' for a,b in zip(base,s)),'defined reference lost under refinement')
            if check is not None:check(sel,x,s)
            obs.setdefault(s,x)
    req(bool(obs),'empty action')
    sets=[{i for i,(a,b) in enumerate(zip(base,s)) if a not in BINARY and b in BINARY} for s in obs]
    return dict(recover=[ids[i] for i in sel],guaranteed_new_binary_count=min(map(len,sets)),possible_new_binary_count=max(map(len,sets)),always_resolved_systems=[ids[i] for i in sorted(set.intersection(*sets))],possibly_resolved_systems=[ids[i] for i in sorted(set.union(*sets))],piece_boxes=boxes,arrangement_representatives=n,outcomes=[dict(statuses=list(s),reading_centers_kWh=[enc(v) for v in x],new_binary=[ids[i] for i,(a,b) in enumerate(zip(base,s)) if a not in BINARY and b in BINARY]) for s,x in sorted(obs.items())])

def plan_rows(rows,groups,base,radius,eligible=None,budget=2,check=None):
    req(type(radius) is F and radius>=0,'nonnegative rational radius required');req(type(budget) is int and 0<=budget<=2,'budget 0–2');ids=[r[0] for r in rows];req(2<=len(ids)<=14 and len(set(ids))==len(ids),'2–14 unique systems');limit(0<len(groups)<=MAX_GROUPS,'group limit');req(status_direct(rows,groups)==base,'invalid baseline')
    nonpoint=[i for i,r in enumerate(rows) if F(r[4])!=q(r[5])];eligible=nonpoint if eligible is None else sorted(eligible);req(len(set(eligible))==len(eligible) and all(i in nonpoint for i in eligible),'invalid eligible actions');acts=[];n=0
    for k in range(min(budget,len(eligible))+1):
        for sel in combinations(eligible,k):
            a=action(rows,groups,base,sel,radius,check);n+=a['arrangement_representatives'];limit(n<=MAX_POINTS_PLAN,'per-plan sample limit');acts.append(a)
    summaries=[]
    for b in range(budget+1):
        pool=[a for a in acts if len(a['recover'])<=b];G=max(a['guaranteed_new_binary_count'] for a in pool);P=max(a['possible_new_binary_count'] for a in pool)
        summaries.append(dict(budget=b,optimal_guaranteed_new_binary_count=G,maximum_possible_new_binary_count=P,guarantee_optimal_subsets=[a['recover'] for a in pool if a['guaranteed_new_binary_count']==G],possible_optimal_subsets=[a['recover'] for a in pool if a['possible_new_binary_count']==P]))
    return dict(schema=SCHEMA,scope=SCOPE,radius_kWh_per_kWp=enc(radius),systems=ids,baseline_statuses=base,eligible=[ids[i] for i in eligible],budget=budget,actions=acts,budget_summary=summaries)

def plan_batch(b,radius,budget=2):
    req(type(b) is dict and type(b.get('feasible_group_masks')) is list,'batch masks required');limit(len(b['feasible_group_masks'])<=MAX_GROUPS,'group limit before replay');replay(b);req(b['confirmation'] and all(r['Qualified']=='YES' for r in b['inputs']),'qualification required')
    rows=[[r[k] for k in ['System','DC_kWp','Reference_lower_kWh','Reference_upper_kWh','Evaluation_lower_kWh','Evaluation_upper_kWh']] for r in b['inputs']];groups=[tuple(i for i in range(len(rows)) if m&(1<<i)) for m in b['feasible_group_masks']]
    return plan_rows(rows,groups,[r['status'] for r in b['results']],radius,budget=budget)

def main():
    try:
        req(len(sys.argv) in (3,4),'Usage: python uncertain_plan.py batch.json radius [0|1|2]');raw=Path(sys.argv[1]).read_bytes();b=read(raw);p=plan_batch(b,F(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)==4 else 2);print(json.dumps({'baseline':b,'plan':p},indent=2,ensure_ascii=False));return 0
    except ResourceHold as e:print(json.dumps({'status':'RESOURCE_HOLD','reason':str(e),'optimality_claim':False}),file=sys.stderr);return 2
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e)}),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
