"""Independent rational finite-event review of R105/R106 proof obligations.
This is synthetic regression, not source-data replay or a proof by testing.
"""
from fractions import Fraction as F
from itertools import combinations,product
import random,json
rng=random.Random(20261213)
INF=None

def ge(u,x): return u is None or u>=x

def groups_pivot(A,U,c):
    n=len(A); out=[]; a=max(A)
    for k in range(1,n+1):
        for T0 in combinations(range(n),k):
            T=set(T0); b=max((A[j] for j in range(n) if j not in T),default=None)
            # independent maximizing-pivot interval feasibility, no max-min cap formula
            for p in T:
                caps=[U[p]]+[None if U[j] is None else U[j]/c for j in T]
                upper=min((v for v in caps if v is not None),default=None)
                if ge(upper,a) and (b is None or upper is None or c*upper>b):
                    out.append(T);break
    return out

def groups_formula(A,U,c):
    n=len(A); a=max(A); out=[]
    for k in range(1,n+1):
        for q in combinations(range(n),k):
            T=set(q); maxU=None if any(U[j] is None for j in T) else max(U[j] for j in T)
            minU=min((U[j] for j in T if U[j] is not None),default=None)
            v=min((x for x in (maxU,None if minU is None else minU/c) if x is not None),default=None)
            b=max((A[j] for j in range(n) if j not in T),default=None)
            if ge(v,a) and (b is None or v is None or c*v>b):out.append(T)
    return out

def direct(Ts,L,V,i,t):
    peers=[T-{i} for T in Ts]
    if any(not Q or sum(L[j] for j in Q)==0 for Q in peers):return ('H',None,None)
    lo=min(sum(L[j] for j in Q)/len(Q) for Q in peers)
    hi=None if any(V[j] is None for Q in peers for j in Q) else max(sum(V[j] for j in Q)/len(Q) for Q in peers)
    return ('B' if V[i] is not None and V[i]<t*lo else 'N' if hi is not None and L[i]>=t*hi else 'U',lo,hi)

def sweep(A,U,L,V,i,c,t):
    n=len(A); a=max(A); events=sorted({a}|{x for x in [*(v/c for v in A),*(v/c for v in U if v is not None),*(v for v in U if v is not None)] if x>=a})
    reps=events+[(x+y)/2 for x,y in zip(events,events[1:])]+[events[-1]+1]
    lows=[];highs=[]; unbounded=False
    # Sort once per focus/metric. None (infinite evaluation upper) handled separately.
    orderL=sorted(range(n),key=lambda j:L[j]); orderV=sorted(range(n),key=lambda j:V[j] if V[j] is not None else F(0),reverse=True)
    for M in reps:
        forced={j for j in range(n) if A[j]>=c*M}; possible={j for j in range(n) if ge(U[j],c*M)}; w={j for j in range(n) if ge(U[j],M)}
        if not w:continue
        if forced<={i} and i in w:return ('H',None,None)
        req=forced-{i}; opt=possible-(forced|{i}); witness=not (forced&w or i in w)
        if any(V[j] is None for j in (possible-{i})):unbounded=True
        for vals,order,outs in ((L,orderL,lows),(V,orderV,highs)):
            if vals is V and unbounded:continue
            mandatory=set(req); optional=[j for j in order if j in opt]
            if witness:
                q=next(j for j in optional if j in w);mandatory.add(q);optional.remove(q)
            s=sum(vals[j] for j in mandatory); k=len(mandatory)
            if k:outs.append(s/k)
            for j in optional:
                k+=1;s+=vals[j];outs.append(s/k)
        if min(lows)==0:return ('H',None,None)
    lo=min(lows);hi=None if unbounded else max(highs)
    return ('B' if V[i] is not None and V[i]<t*lo else 'N' if hi is not None and L[i]>=t*hi else 'U',lo,hi)

count=0;groups=0;cases=0;hold=0
for k in range(2200):
    n=rng.randrange(2,7); c=rng.choice([F(1),F(1,2),F(19,20),F(3,4)]);t=rng.choice([F(1),F(1,2),F(19,20),F(6,5)])
    A=[F(rng.randrange(5)) for _ in range(n)]; U=[rng.choice([a,a+F(1,2),a+2,None]) for a in A]
    L=[F(rng.randrange(5)) for _ in range(n)]; V=[rng.choice([a,a+F(1,2),a+2,None]) for a in L]
    if k%13==0:A=[F(0)]*n;U=[F(0)]*n
    p=groups_pivot(A,U,c);q=groups_formula(A,U,c);assert {frozenset(x) for x in p}=={frozenset(x) for x in q};groups+=2**n-1
    for i in range(n):
        d=direct(p,L,V,i,t);s=sweep(A,U,L,V,i,c,t);assert d==s,(A,U,L,V,i,c,t,d,s);count+=1;hold+=d[0]=='H'
    cases+=1
# Scalar query finite arrangement: directly enumerate statuses at each atom; compare every event and interior split.
# Each open cell representative may be present in both branches if split interior. Strict/inclusive at event points separately.
scases=0;splits=0;pres=0;maxchecks=0
for k in range(1200):
    n=rng.randrange(2,6); c=rng.choice([F(1),F(1,2),F(19,20)]);t=rng.choice([F(1),F(19,20),F(6,5)]); A=F(rng.randrange(5)); xs=[F(rng.randrange(6)) for _ in range(n-1)];ys=[F(rng.randrange(6)) for _ in range(n)];M=max(xs)
    E={c*M}|{v/c for v in xs if v>=c*M};E={x for x in E if x>=A};points=sorted(E|{A});atoms=[]
    for j,x in enumerate(points):
        atoms.append((x,True));atoms.append(((x+points[j+1])/2 if j+1<len(points) else x+1,False))
    rows=[]
    for x,_ in atoms:
        X=[x,*xs];T={j for j,v in enumerate(X) if v>=c*max(X)};rows.append([direct([T],ys,ys,i,t)[0] for i in range(n)])
    def cert(rs,i):
        s={r[i] for r in rs};return 'H' if 'H' in s else next(iter(s)) if len(s)==1 else 'U'
    base=[cert(rows,i) for i in range(n)]
    def score(L,R):
        global pres
        if not L or not R:return None
        vals=[]
        for branch in (L,R):
            now=[cert(branch,i) for i in range(n)]
            for b,a in zip(base,now):
                if b in 'BN':assert b==a;pres+=1
            vals.append(sum(b not in 'BN' and a in 'BN' for b,a in zip(base,now)))
        return min(vals),max(vals)
    ev=[];allsc=[]
    for j,(x,ispoint) in enumerate(atoms):
        vs=[score(rows[:j],rows[j:]),score(rows[:j+1],rows[j+1:])] if ispoint else [score(rows[:j+1],rows[j:])]
        for v in vs:
            if v is not None:
                allsc.append(v);splits+=1
                if ispoint and x in E:ev.append(v)
    assert max(allsc,default=(0,0))==max(ev,default=(0,0)),(A,xs,ys,c,t,E,allsc,ev)
    scases+=1;maxchecks+=1
out={'scope':'synthetic exact rational regression only','seed':20261213,'interval_cases':cases,'proposed_group_checks':groups,'focus_status_and_endpoint_checks':count,'hold_cases':hold,'scalar_cases':scases,'feasible_split_scores':splits,'initial_binary_preservation_checks':pres,'finite_event_optimum_checks':maxchecks,'status':'PASS'}
print(json.dumps(out,indent=2))
