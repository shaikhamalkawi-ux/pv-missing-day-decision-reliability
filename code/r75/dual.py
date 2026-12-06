"""Exact two-period certificates under independent nonnegative intervals.
None = +infinity, finite endpoints use Fraction. 0 unresolved, 1 BELOW,
2 NOT BELOW, 3 HOLD. No empirical or measurement-error guarantee.
"""
from fractions import Fraction as F
from r66_sweep import bounds_sweep

def check(A,U,L,V,c,t):
    A=list(map(F,A));L=list(map(F,L));U=[None if q is None else F(q) for q in U];V=[None if q is None else F(q) for q in V];c,t=F(c),F(t)
    J=len(A);assert J>=2 and len(U)==len(L)==len(V)==J and 0<c<=1 and t>0
    assert all(l>=0 and (u is None or l<=u) for l,u in zip(A,U)) and all(l>=0 and (u is None or l<=u) for l,u in zip(L,V))
    return A,U,L,V,c,t

def classify(lo,hi,li,ui,t):
    if lo is None or lo==0:return 3
    if ui is not None and ui<t*lo:return 1
    if hi is not None and li>=t*hi:return 2
    return 0

def sweep(A,U,L,V,c=F(19,20),t=F(19,20)):
    A,U,L,V,c,t=check(A,U,L,V,c,t)
    # The two calls use the R72 maximum-event sweep and finite mean extrema.
    b=bounds_sweep(A,U,L,c)
    h=bounds_sweep(A,U,[l if v is None else v for l,v in zip(L,V)],c)
    # Any possible unbounded peer makes the supremum infinite; focus excluded.
    possible=[u is None or u>=c*max(A[k] for k in range(len(A)) if k!=j) for j,u in enumerate(U)]
    out=[]
    for i in range(len(A)):
        if b[i] is None:out.append((3,None,None));continue
        assert h[i] is not None
        lo=b[i][0];hi=None if any(j!=i and possible[j] and V[j] is None for j in range(len(A))) else h[i][1]
        out.append((classify(lo,hi,L[i],V[i],t),lo,hi))
    return out

def witness_groups(A,U,c):
    # Independent exhaustive subset and pivot witness check (not event sweep).
    J=len(A);a=max(A);groups=[]
    for bits in range(1,1<<J):
        T=tuple(j for j in range(J) if bits>>j&1);b=max((A[j] for j in range(J) if not bits>>j&1),default=F(-1))
        for r in T:
            finite=[u/c for j in T if (u:=U[j]) is not None]+([] if U[r] is None else [U[r]])
            if not finite or (min(finite)>=a and c*min(finite)>b):groups.append(T);break
    assert groups
    return groups

def brute(A,U,L,V,c=F(19,20),t=F(19,20)):
    A,U,L,V,c,t=check(A,U,L,V,c,t);groups=witness_groups(A,U,c);out=[]
    for i in range(len(A)):
        Q=[tuple(j for j in T if j!=i) for T in groups]
        if any(not S or all(L[j]==0 for j in S) for S in Q):out.append((3,None,None));continue
        lo=min(sum(L[j] for j in S)/len(S) for S in Q)
        hi=None if any(V[j] is None for S in Q for j in S) else max(sum(V[j] for j in S)/len(S) for S in Q)
        out.append((classify(lo,hi,L[i],V[i],t),lo,hi))
    return out,groups

def endpoint_flags(A,U,L,V,c,t):
    # Independent binary feasibility through evaluation extremes. For each
    # feasible T, use sign of upper/lower affine margin, not means or classify().
    groups=witness_groups(A,U,c);out=[]
    for i in range(len(A)):
        flags=set()
        for T in groups:
            Q=[j for j in T if j!=i];n=len(Q)
            if not n or sum(L[j] for j in Q)==0:flags={3};break
            # Is BELOW possible? choose low focus and high peers; any infinite
            # peer admits a sufficiently large finite value. Strict boundary.
            if any(V[j] is None for j in Q) or n*L[i]<t*sum(V[j] for j in Q):flags.add(1)
            # Is NOT BELOW possible? choose high focus and low peers.
            if V[i] is None or n*V[i]>=t*sum(L[j] for j in Q):flags.add(2)
        assert flags
        out.append(next(iter(flags)) if len(flags)==1 else 0)
    return out

if __name__=='__main__':
    import random,json,argparse
    from pathlib import Path
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    rng=random.Random(7320261205);cases=1200;focus=groups=proposals=monotone=issued=hold=ties=0
    for n in range(cases):
        J=rng.randrange(2,9);A=[F(rng.randrange(0,101),rng.choice([1,2,3])) for _ in range(J)];L=[F(rng.randrange(0,101),rng.choice([1,2,3])) for _ in range(J)]
        if n%7==0:A=[F(rng.choice([0,19,20,40])) for _ in A];L=[F(rng.choice([0,19,20,40])) for _ in L]
        U=[rng.choice([None,a,a+F(rng.randrange(0,81),3)]) for a in A];V=[rng.choice([None,l,l+F(rng.randrange(0,81),3)]) for l in L];c=rng.choice([F(1),F(19,20),F(9,10),F(39,40),F(1,2)]);t=rng.choice([F(1),F(19,20),F(9,10),F(1,2)])
        b,g=brute(A,U,L,V,c,t);s=sweep(A,U,L,V,c,t);assert b==s,(A,U,L,V,c,t,b,s)
        assert [r[0] for r in s]==endpoint_flags(A,U,L,V,c,t)
        groups+=len(g);proposals+=(1<<J)-1;focus+=J
        # Draw finite point inside the original box and narrow around it.
        x=[a+((F(rng.randrange(0,101),1) if u is None else (u-a)*F(rng.randrange(0,11),10))) for a,u in zip(A,U)]
        y=[l+((F(rng.randrange(0,101),1) if v is None else (v-l)*F(rng.randrange(0,11),10))) for l,v in zip(L,V)]
        A2=[(a+q)/2 for a,q in zip(A,x)];L2=[(l+q)/2 for l,q in zip(L,y)];U2=[q+F(1) if u is None else (u+q)/2 for u,q in zip(U,x)];V2=[q+F(1) if v is None else (v+q)/2 for v,q in zip(V,y)]
        s2=sweep(A2,U2,L2,V2,c,t);truth=sweep(x,x,y,y,c,t)
        for j in range(J):
            assert s[j][0] not in (1,2) or s[j][0]==s2[j][0]==truth[j][0]
            assert s2[j][0] not in (1,2) or s2[j][0]==truth[j][0]
            monotone+=1;issued+=s[j][0] in (1,2);hold+=s[j][0]==3
    fixtures=[([100,100],[100,100],[95,100],[95,100],F(19,20),[2,2]),([100,100],[100,100],[94,100],[94,100],F(19,20),[1,2]),([100,100],[100,100],[95,100],[None,100],F(19,20),[2,0]),([100,100],[100,100],[0,100],[None,100],F(19,20),[0,3]),([100,0],[100,None],[100,100],[100,100],F(19,20),[3,3])]
    for A,U,L,V,t,expect in fixtures:
        assert [z[0] for z in sweep(A,U,L,V,t=t)]==expect,(A,U,L,V,sweep(A,U,L,V,t=t),expect)
    args.out.write_text(json.dumps(dict(status='PASS',synthetic_cases=cases,proposed_subsets=proposals,feasible_subsets=groups,focus_parity=focus,endpoint_flag_parity=focus,nested_and_truth_focus_checks=monotone,issued=issued,held=hold,explicit_boundary_fixtures=len(fixtures)),indent=2)+'\n')
    print(args.out.read_text())
