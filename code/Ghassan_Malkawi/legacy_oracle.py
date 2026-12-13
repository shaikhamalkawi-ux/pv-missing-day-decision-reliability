"""Independent exact oracle: constructive pivots at critical maxima, using Fraction."""
import json,random,subprocess,time
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).parent; C=F(19,20)
def oracle(rows,focus):
    n=len(rows); a=[]; b=[]
    for r in rows:
        cap=F(r[1]); x=[None if v=='' else F(v)/cap for v in r[2:6]]; a.append(x[:2]);b.append(x[2:])
    cuts=sorted({F(0)}|{v for l,u in a for v in (l,u,l/C,None if u is None else u/C) if v is not None})
    pivots=set(cuts)|{(l+h)/2 for l,h in zip(cuts,cuts[1:])}|{cuts[-1]+1}; groups=set()
    for m in pivots:
        if any(l>m for l,u in a):continue
        mem=[i for i,(l,u) in enumerate(a) if (u is None or u>=C*m) and l<=m]
        out=[i for i,(l,u) in enumerate(a) if l<C*m]
        for pivot,(l,u) in enumerate(a):
            if not (l<=m and (u is None or m<=u)): continue
            if any(i not in mem and i not in out for i in range(n)): continue
            forced={i for i in range(n) if i not in out}|{pivot}
            if not forced.issubset(mem):continue
            opt=sorted(set(mem)-forced)
            for k in range(1<<len(opt)):
                groups.add(tuple(sorted(forced|{i for j,i in enumerate(opt) if k&(1<<j)})))
    if not groups: raise ValueError("No feasible group")
    lo=[];hi=[]
    for g in groups:
        p=[i for i in g if i!=focus]
        if not p or sum(b[i][0] for i in p)==0:return dict(status='HOLD',groups=sorted(groups))
        lo.append(sum(b[i][0] for i in p)/len(p));hi.append(None if any(b[i][1] is None for i in p) else sum(b[i][1] for i in p)/len(p))
    bmin=min(lo);bmax=None if None in hi else max(hi); l,u=b[focus]
    status='BELOW' if u is not None and u<C*bmin else 'NOT_BELOW' if bmax is not None and l>=C*bmax else 'UNRESOLVED'
    def enc(x):return None if x is None else [str(x.numerator),str(x.denominator)]
    return dict(status=status,groups=sorted(groups),bmin=enc(bmin),bmax=enc(bmax),lower=enc(F(0) if bmax is None else 100*l/bmax),upper=enc(None if u is None else 100*u/bmin))
