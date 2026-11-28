"""Exact maximum-event sweep for interval-bounded near-best peer means.
Independent nonnegative intervals [A,U]; None is +infinity. No epsilon.
For a focus, None output means some feasible reference is empty or zero.
"""
from fractions import Fraction as F

def bounds_sweep(A,U,y,c=F(19,20),focus=None):
    A=list(map(F,A));U=[None if u is None else F(u) for u in U];y=list(map(F,y));c=F(c)
    J=len(A);assert J>=2 and len(U)==len(y)==J and 0<c<=1
    assert all(a>=0 and (u is None or u>=a) and z>=0 for a,u,z in zip(A,U,y))
    ids=range(J);fs=list(ids) if focus is None else [focus];a=max(A)
    B={a}
    for l,u in zip(A,U):
        for z in [l/c]+([] if u is None else [u,u/c]):
            if z>=a:B.add(z)
    B=sorted(B);Mvals=B+[(l+r)/2 for l,r in zip(B,B[1:])]+[B[-1]+1]
    # Sort once; prefix scans in this order are exact mean extrema.
    order=sorted(ids,key=lambda j:(y[j],j))
    lo={i:None for i in fs};hi=lo.copy();bad=set();active=0
    for M in Mvals:
        q=c*M;must={j for j in ids if A[j]>=q};possible={j for j in ids if U[j] is None or U[j]>=q}
        winners={j for j in ids if U[j] is None or U[j]>=M}
        if not winners:continue
        active+=1;assert must<=possible and winners<=possible
        pivot_free=bool(must&winners)
        for i in fs:
            if i in bad:continue
            req=must-{i};opt=possible-must-{i};free=pivot_free or i in winners
            if free and not req:
                bad.add(i);continue # empty peer group feasible
            forced=winners & opt
            assert free or forced
            for asc in [True,False]:
                seq=order if asc else order[::-1]
                Q=set(req)
                if not free:Q.add(next(j for j in seq if j in forced))
                n=len(Q);s=sum((y[j] for j in Q),F(0));v=s/n
                for j in seq:
                    if j not in opt or j in Q:continue
                    n+=1;s+=y[j];z=s/n
                    v=min(v,z) if asc else max(v,z)
                if asc:
                    if v==0:bad.add(i);break
                    lo[i]=v if lo[i] is None else min(lo[i],v)
                else:hi[i]=v if hi[i] is None else max(hi[i],v)
    assert active
    result=[None if i in bad else (lo[i],hi[i]) for i in fs]
    assert all(z is None or (z[0] is not None and z[1] is not None and 0<z[0]<=z[1]) for z in result)
    return result if focus is None else result[0]

def bounds_brute(A,U,y,c):
    """Independent exhaustive subset/pivot witness test, exact rational."""
    A=list(map(F,A));U=[None if z is None else F(z) for z in U];y=list(map(F,y));c=F(c);J=len(A);a=max(A)
    fam=[]
    for s in range(1,1<<J):
        T=[j for j in range(J) if s>>j&1];O=[j for j in range(J) if not (s>>j&1)]
        b=max([A[j] for j in O],default=F(-1));feasible=False
        for r in T:
            upper=[U[r]]+[None if U[j] is None else U[j]/c for j in T]
            cap=min([z for z in upper if z is not None],default=None)
            if cap is None or (cap>=a and c*cap>b):feasible=True;break
        if feasible:fam.append(T)
    assert fam
    out=[]
    for i in range(J):
        vals=[]
        for T in fam:
            p=[j for j in T if j!=i]
            if not p or not any(y[j]>0 for j in p):vals=[];break
            vals.append(sum(y[j] for j in p)/len(p))
        out.append((min(vals),max(vals)) if vals else None)
    return out,len(fam)

if __name__=='__main__':
    import random,time,json
    rng=random.Random(6620261128);cases=1600;props=feasible=focus_checks=held=0
    for n in range(cases):
        J=rng.randint(2,9);A=[rng.randrange(0,101) for j in range(J)]
        U=[rng.choice([None,a,a+rng.randrange(0,81)]) for a in A];y=[rng.randrange(0,121) for j in range(J)]
        c=rng.choice([F(1),F(19,20),F(9,10),F(39,40),F(1,2)])
        if n%10==0:A=[rng.choice([0,19,20,40]) for j in range(J)];U=[rng.choice([None,a]) for a in A]
        b,N=bounds_brute(A,U,y,c);s=bounds_sweep(A,U,y,c);assert b==s,(A,U,y,c,b,s)
        props+=(1<<J)-1;feasible+=N;focus_checks+=J;held+=sum(x is None for x in s)
    # exact benchmark includes finite/infinite boxes and reports local timing only
    sizes=[]
    for J,k in [(14,3),(100,20),(100,100),(200,40)]:
        A=[rng.randrange(30,101) for j in range(J)];U=[a if j>=k else (None if j%2 else a+40) for j,a in enumerate(A)];y=[rng.randrange(1,121) for j in range(J)]
        start=time.perf_counter();z=bounds_sweep(A,U,y);secs=time.perf_counter()-start
        sizes.append({'candidates':J,'uncertain':k,'seconds_all_focuses':secs,'defined':sum(x is not None for x in z)})
    print(json.dumps({'status':'PASS','cases':cases,'proposed_subsets':props,'feasible_subsets':feasible,'focus_checks':focus_checks,'held':held,'timing_synthetic':sizes,'scope':'exact rational synthetic parity; timing is local implementation only'},indent=2))
