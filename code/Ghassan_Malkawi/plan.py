#!/usr/bin/env python3
"""Exact one-evaluation-total conditional planning, not a claim of obtainable evidence.
All arithmetic uses Fraction. None represents an unbounded upper endpoint.
"""
import json,sys,hashlib
from fractions import Fraction as F
from pathlib import Path
from verify_certificate import read,req
from verify_batch import replay
from legacy_oracle import oracle
C=F(19,20); BINARY={'BELOW','NOT_BELOW'}
SCHEMA='R84-one-evaluation-total-plan-1.0'
SCOPE='Hypothetical exact recovery of ONE finite evaluation-month total within its declared interval; reference intervals, other evaluation bounds, capacities, source declarations and qualification held fixed. No probability, availability, cost, physical fault, field effectiveness, simultaneous recovery or provenance claim. Plans are conditional; do not use hypothetical values as evidence.'

def enc(x):return None if x is None else [str(x.numerator),str(x.denominator)]
def fval(x):return None if x=='' else F(x)
def prepare(rows,groups):
    caps=[F(r[1]) for r in rows]; lows=[F(r[4])/c for r,c in zip(rows,caps)]; ups=[None if r[5]=='' else F(r[5])/c for r,c in zip(rows,caps)]
    # Precompute peer sets once, independent of candidate value.
    pp=[]
    for f in range(len(rows)):
        pgs=[tuple(i for i in g if i!=f) for g in groups]
        pp.append([(p,sum((lows[i] for i in p),F(0)),sum((ups[i] or F(0) for i in p),F(0)),sum(ups[i] is None for i in p)) for p in pgs])
    return caps,lows,ups,pp

def rules(j,f,caps,lows,ups,pp):
    # HOLD priority: permanent undefined/zero peer, or zero at candidate x=0.
    # For focus reveal B: x < b, NB: x >= n. For peer reveal B: x > b, NB: x <= n.
    # None threshold means the predicate is impossible, except constant flags.
    always_hold=False; zero_hold=False; b_possible=True;n_possible=True;b_cuts=[];n_cuts=[]
    cj=caps[j]
    for p,L,U,missing in pp[f]:
        if not p:always_hold=True;break
        k=len(p)
        if j==f:
            if L==0:always_hold=True;break
            b_cuts.append(C*L*cj/k)
            if missing:n_possible=False
            else:n_cuts.append(C*U*cj/k)
        elif j in p:
            otherL=L-lows[j];otherU=U-(ups[j] or F(0));otherMissing=missing-int(ups[j] is None)
            if otherL==0:zero_hold=True
            if ups[f] is None:b_possible=False
            else:b_cuts.append((ups[f]*k/C-otherL)*cj)
            if otherMissing:n_possible=False
            else:n_cuts.append((lows[f]*k/C-otherU)*cj)
        else:
            if L==0:always_hold=True;break
            if ups[f] is None or not ups[f]<C*L/k:b_possible=False
            if missing or not lows[f]>=C*U/k:n_possible=False
    if always_hold:return dict(hold='ALWAYS',below='NEVER',not_below='NEVER',b=None,n=None)
    if j==f:
        return dict(hold='NEVER',below='LT' if b_possible else 'NEVER',not_below='GE' if n_possible else 'NEVER',b=min(b_cuts) if b_possible else None,n=max(n_cuts) if n_possible else None)
    return dict(hold='ZERO_ONLY' if zero_hold else 'NEVER',below=('GT' if b_cuts else 'ALWAYS') if b_possible else 'NEVER',not_below=('LE' if n_cuts else 'ALWAYS') if n_possible else 'NEVER',b=max(b_cuts) if b_possible and b_cuts else None,n=min(n_cuts) if n_possible and n_cuts else None)

def classify(r,x):
    if r['hold']=='ALWAYS' or (r['hold']=='ZERO_ONLY' and x==0):return 'HOLD'
    b=r['below'];n=r['not_below'];bs=b=='ALWAYS' or b=='LT' and x<r['b'] or b=='GT' and x>r['b'];ns=n=='ALWAYS' or n=='GE' and x>=r['n'] or n=='LE' and x<=r['n']
    if bs and ns:raise ValueError('contradictory exact predicates')
    return 'BELOW' if bs else 'NOT_BELOW' if ns else 'UNRESOLVED'

def plan_rows(rows,groups,base):
    ids=[r[0] for r in rows];caps,lows,ups,pp=prepare(rows,groups);actions=[]
    for j,r in enumerate(rows):
        lo,hi=F(r[4]),fval(r[5]);
        if lo==hi:continue
        ruleset=[rules(j,f,caps,lows,ups,pp) for f in range(len(rows))]
        cuts={lo};
        if hi is not None:cuts.add(hi)
        for ru in ruleset:
            for x in [ru['b'],ru['n'],F(0) if ru['hold']=='ZERO_ONLY' else None]:
                if x is not None and lo<=x and (hi is None or x<=hi):cuts.add(x)
        cuts=sorted(cuts);cells=[]
        def cell(l,u,kind,x):
            states=[classify(ru,x) for ru in ruleset];new=[ids[i] for i,(a,b) in enumerate(zip(base,states)) if a not in BINARY and b in BINARY]
            req(all(a not in BINARY or a==b for a,b in zip(base,states)),'binary decision lost under narrowing')
            req(all(a=='HOLD' or b!='HOLD' for a,b in zip(base,states)),'defined reference lost under narrowing')
            cells.append(dict(kind=kind,lower=enc(l),upper=enc(u),witness=enc(x),statuses=states,new_binary=new))
        for i,x in enumerate(cuts):
            cell(x,x,'POINT',x)
            if i+1<len(cuts):cell(x,cuts[i+1],'OPEN',(x+cuts[i+1])/2)
        if hi is None:cell(cuts[-1],None,'OPEN',cuts[-1]+1)
        counts=[len(c['new_binary']) for c in cells];guaranteed=set(cells[0]['new_binary']);possible=set()
        for c in cells:guaranteed.intersection_update(c['new_binary']);possible.update(c['new_binary'])
        actions.append(dict(system=ids[j],evaluation_interval_kWh=[enc(lo),enc(hi)],guaranteed_new_binary_count=min(counts),possible_new_binary_count=max(counts),always_resolved_systems=[s for s in ids if s in guaranteed],possibly_resolved_systems=[s for s in ids if s in possible],cells=cells))
    # Input order retained; no costs/probabilities or preferred action inferred.
    return dict(schema=SCHEMA,scope=SCOPE,systems=ids,baseline_statuses=base,actions=actions)

def plan_batch(b):
    replay(b)
    req(b['confirmation'] and all(r['Qualified']=='YES' for r in b['inputs']),'qualification gate must pass before planning')
    rows=[[r[k] for k in ['System','DC_kWp','Reference_lower_kWh','Reference_upper_kWh','Evaluation_lower_kWh','Evaluation_upper_kWh']] for r in b['inputs']]
    groups=[tuple(i for i in range(len(rows)) if m&(1<<i)) for m in b['feasible_group_masks']]
    return plan_rows(rows,groups,[r['status'] for r in b['results']])

def main():
    try:
        req(len(sys.argv)==2,'Usage: python plan.py verified_R82_batch.json');raw=Path(sys.argv[1]).read_bytes();p=plan_batch(read(raw));p['baseline_sha256']=hashlib.sha256(raw).hexdigest();print(json.dumps(p,indent=2,ensure_ascii=False));return 0
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e)}),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
