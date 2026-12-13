#!/usr/bin/env python3
"""Exact conditional budget <=2 planning. No physical or economic guarantee.
Affine sign arrangement in recovered raw-kWh coordinates; exact Fraction arithmetic.
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys,json,hashlib
from verify_certificate import read,req,enc
from verify_batch import replay
from legacy_oracle import oracle
C=F(19,20);BINARY={'BELOW','NOT_BELOW'}
SCHEMA='R85-conditional-budget-plan-1.0'
SCOPE='At most two distinct evaluation-month totals, each recovered exactly at a finite value in its declared nonnegative interval; Cartesian domain; all reference-month bounds, other evaluation bounds, capacities, source declarations and qualification fixed. Unit count of hypothetical total recoveries, not endpoint counts, monetary cost, availability, probability, physical calibration, field efficacy or fault diagnosis. No inference across panels. Exact planning conditional on these assumptions only.'
MAX_GROUPS=1024;MAX_LINES=80;MAX_POINTS_ACTION=25000;MAX_POINTS_PLAN=150000
class ResourceHold(ValueError):pass

def limit(ok,msg):
    if not ok:raise ResourceHold(msg)
def q(s):return None if s=='' else F(s)
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,v):return tuple(x*v for x in a)
def constant(v,d):return (F(v),)+(F(0),)*d
def term(i,sel,cap,v):
    if i not in sel:return constant(v,len(sel)) if v is not None else None
    a=list(constant(0,len(sel)));a[1+sel.index(i)]=1/cap;return tuple(a)
def total(ts,d):
    a=constant(0,d)
    for t in ts:
        if t is None:return None
        a=plus(a,t)
    return a

def compress(ineq,strict):
    """Conjunction of affine >=0 or >0: discard tautological constants,
    retain tightest constant for positively proportional nonconstant coefficients."""
    by={}
    for a in ineq:
        if a is None:return None
        if not any(a[1:]):
            if not (a[0]>0 if strict else a[0]>=0):return None
            continue
        scale=next(abs(v) for v in a[1:] if v)
        a=mul(a,1/scale);key=a[1:]
        if key not in by or a[0]<by[key][0]:by[key]=a
    return tuple(sorted(by.values()))

def predicates(rows,groups,sel):
    d=len(sel);caps=[F(r[1]) for r in rows];lo=[term(i,sel,caps[i],F(r[4])/caps[i]) for i,r in enumerate(rows)];hi=[term(i,sel,caps[i],None if r[5]=='' else F(r[5])/caps[i]) for i,r in enumerate(rows)]
    rules=[]
    for f in range(len(rows)):
        positive=[];below=[];notbelow=[]
        for g in groups:
            p=[i for i in g if i!=f];k=len(p)
            if not k:positive.append(constant(0,d));continue
            L=total([lo[i] for i in p],d);U=total([hi[i] for i in p],d)
            positive.append(L)
            below.append(None if hi[f] is None else plus(mul(L,C/k),mul(hi[f],-1)))
            notbelow.append(None if U is None else plus(lo[f],mul(U,-C/k)))
        P=compress(positive,True)
        if P is None:rules.append((None,None,None));continue
        rules.append((P,compress(below,True),compress(notbelow,False)))
    return rules

def eval_aff(a,x):return a[0]+sum((c*v for c,v in zip(a[1:],x)),F(0))
def satis(cs,x,strict):return cs is not None and all((eval_aff(c,x)>0 if strict else eval_aff(c,x)>=0) for c in cs)
def classify(rules,x):
    out=[]
    for p,b,n in rules:
        if not satis(p,x,True):out.append('HOLD');continue
        B=satis(b,x,True);N=satis(n,x,False);req(not(B and N),'contradictory statuses');out.append('BELOW' if B else 'NOT_BELOW' if N else 'UNRESOLVED')
    return out

def canonical_line(a):
    s=next(v for v in a[1:] if v);return mul(a,1/s)
def lines(rules):return sorted({canonical_line(a) for r in rules for c in r if c is not None for a in c})
def inside(x,b):return b[0]<=x and (b[1] is None or x<=b[1])
def axis_samples(cuts,b):
    v=sorted({b[0]}|({b[1]} if b[1] is not None else set())|{x for x in cuts if inside(x,b)})
    out=[]
    for i,x in enumerate(v):
        out.append(x)
        if i+1<len(v):out.append((x+v[i+1])/2)
    if b[1] is None:out.append(v[-1]+1)
    return out

def witnesses(L,bounds):
    d=len(bounds);limit(len(L)<=MAX_LINES,'affine line limit exceeded')
    if d==0:yield ();return
    if d==1:
        for x in axis_samples([-a/b for a,b in L],bounds[0]):yield (x,)
        return
    # Include both finite horizontal box edges in the arrangement when
    # determining event x-coordinates. Intersections outside the y interval
    # may produce redundant x cuts but cannot omit a sign cell.
    xdom,ydom=bounds;V=list(L)+[(-ydom[0],F(0),F(1))]
    if ydom[1] is not None:V.append((-ydom[1],F(0),F(1)))
    cuts=[-a/b for a,b,c in V if c==0 and b]
    for (a,b,c),(d,e,f) in combinations(V,2):
        det=b*f-e*c
        if det:cuts.append((c*d-a*f)/det)
    n=0
    for x in axis_samples(cuts,xdom):
        for y in axis_samples([-(a+b*x)/c for a,b,c in V if c],ydom):
            n+=1;limit(n<=MAX_POINTS_ACTION,'per-action exact sample limit exceeded');yield (x,y)

def action(rows,groups,base,sel):
    rules=predicates(rows,groups,sel);L=lines(rules);bounds=[(F(rows[i][4]),q(rows[i][5])) for i in sel];ids=[r[0] for r in rows];observed={};n=0
    for x in witnesses(L,bounds):
        s=tuple(classify(rules,x));n+=1
        req(all(a not in BINARY or a==b for a,b in zip(base,s)),'binary lost under narrowing')
        req(all(a=='HOLD' or b!='HOLD' for a,b in zip(base,s)),'defined reference lost under narrowing')
        if s not in observed:observed[s]=x
    outcomes=[];sets=[]
    for s,x in sorted(observed.items()):
        newly=[i for i,(a,b) in enumerate(zip(base,s)) if a not in BINARY and b in BINARY];sets.append(set(newly))
        outcomes.append(dict(statuses=list(s),witness_kWh=[enc(v) for v in x],new_binary=[ids[i] for i in newly]))
    req(bool(sets),'no arrangement representatives');counts=list(map(len,sets));always=set.intersection(*sets);possible=set.union(*sets)
    return dict(recover=[ids[i] for i in sel],domains_kWh=[[enc(a),enc(b)] for a,b in bounds],guaranteed_new_binary_count=min(counts),possible_new_binary_count=max(counts),always_resolved_systems=[ids[i] for i in sorted(always)],possibly_resolved_systems=[ids[i] for i in sorted(possible)],distinct_affine_lines=len(L),arrangement_representatives=n,outcomes=outcomes)

def plan_rows(rows,groups,base,eligible=None,budget=2):
    req(type(budget) is int and 0<=budget<=2,'budget must be integer 0–2');ids=[r[0] for r in rows];req(2<=len(ids)<=14,'2–14 systems');req(len(base)==len(ids) and all(x in BINARY|{'HOLD','UNRESOLVED'} for x in base),'invalid baseline');limit(0<len(groups)<=MAX_GROUPS,'feasible-group resource limit exceeded')
    nonpoint=[i for i,r in enumerate(rows) if F(r[4])!=q(r[5])];eligible=nonpoint if eligible is None else sorted(eligible)
    req(len(set(eligible))==len(eligible) and all(i in nonpoint for i in eligible),'eligible action must be a unique nonpoint evaluation total')
    acts=[];n=0
    for k in range(min(budget,len(eligible))+1):
        for sel in combinations(eligible,k):
            a=action(rows,groups,base,sel);n+=a['arrangement_representatives'];limit(n<=MAX_POINTS_PLAN,'per-plan exact sample limit exceeded');acts.append(a)
    summaries=[]
    for b in range(budget+1):
        pool=[a for a in acts if len(a['recover'])<=b];G=max(a['guaranteed_new_binary_count'] for a in pool);P=max(a['possible_new_binary_count'] for a in pool)
        summaries.append(dict(budget=b,optimal_guaranteed_new_binary_count=G,maximum_possible_new_binary_count=P,guarantee_optimal_subsets=[a['recover'] for a in pool if a['guaranteed_new_binary_count']==G],possible_optimal_subsets=[a['recover'] for a in pool if a['possible_new_binary_count']==P]))
    return dict(schema=SCHEMA,scope=SCOPE,systems=ids,baseline_statuses=base,eligible=[ids[i] for i in eligible],budget=budget,actions=acts,budget_summary=summaries,resource_limits={'groups':MAX_GROUPS,'lines_per_action':MAX_LINES,'samples_per_action':MAX_POINTS_ACTION,'samples_per_plan':MAX_POINTS_PLAN})

def plan_batch(b,budget=2):
    # Cheap preliminary mask-count guard before potentially expensive replay.
    req(type(b) is dict and type(b.get('feasible_group_masks')) is list,'batch masks required');limit(len(b['feasible_group_masks'])<=MAX_GROUPS,'feasible-group resource limit exceeded before replay')
    replay(b);req(b['confirmation'] and all(r['Qualified']=='YES' for r in b['inputs']),'qualification gate must pass before planning')
    rows=[[r[k] for k in ['System','DC_kWp','Reference_lower_kWh','Reference_upper_kWh','Evaluation_lower_kWh','Evaluation_upper_kWh']] for r in b['inputs']]
    groups=[tuple(i for i in range(len(rows)) if m&(1<<i)) for m in b['feasible_group_masks']]
    return plan_rows(rows,groups,[r['status'] for r in b['results']],budget=budget)

def main():
    try:
        req(len(sys.argv) in (2,3),'Usage: python budget_plan.py batch.json [0|1|2]');raw=Path(sys.argv[1]).read_bytes();b=read(raw);p=plan_batch(b,int(sys.argv[2]) if len(sys.argv)==3 else 2);p['baseline_sha256']=hashlib.sha256(raw).hexdigest();print(json.dumps(p,indent=2,ensure_ascii=False));return 0
    except ResourceHold as e:print(json.dumps({'status':'RESOURCE_HOLD','reason':str(e),'optimality_claim':False}),file=sys.stderr);return 2
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e)}),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
