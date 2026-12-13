#!/usr/bin/env python3
"""Third representation: all groups and all maximizing pivots, one-dimensional affine inequalities."""
import itertools,random,json,argparse
from pathlib import Path
from fractions import Fraction as F
from scalar_query import Model,dom,intersection,status,uni,labels,B,N,H,binary,new

def constrain(d,a,b,strict=False):
    # a*x+b >= 0, or >0 for strict constraint.
    if a==0:return d if b>0 or (b==0 and not strict) else None
    r=-F(b,a)
    if a>0:return intersection(d,dom(r,lc=not strict))
    return intersection(d,dom(0,r,uc=not strict))

def independent(x,y,j,d):
    n=len(x);v=[(int(i==j),0 if i==j else a) for i,a in enumerate(x)];gs=set()
    for bits in range(1,1<<n):
        g=tuple(i for i in range(n) if bits>>i&1)
        for k in g:
            a,b=v[k];di=d
            for i,(p,q) in enumerate(v):
                di=constrain(di,a-p,b-q)
                if di is None:break
                if i in g:di=constrain(di,20*p-19*a,20*q-19*b)
                else:di=constrain(di,19*a-20*p,19*b-20*q,True)
                if di is None:break
            if di is not None:gs.add(g);break
    assert gs
    # Independently compute status sets using exact ratio; zero/empty explicitly.
    s=[]
    for i in range(n):
        a=0
        for g in gs:
            v=[y[k] for k in g if i!=k]
            a|=H if not v or sum(v)==0 else B if F(y[i]*len(v),sum(v))<F(19,20) else N
        s.append(a)
    return gs,tuple(s)

def main(out):
    r=random.Random(20261211);checks=0;split_checks=0;fixtures=0;empty=0
    cases=[((0,0,0),(0,1,0),0),((20,19,1),(19,20,20),0),((20,19,19),(20,19,20),2),((1,1),(0,1),0),((0,20,19),(19,20,19),0)]
    cases += [(tuple(r.randint(0,30) for _ in range(n)),tuple(r.randint(0,30) for _ in range(n)),r.randrange(n)) for n in [r.randint(2,5) for _ in range(320)]]
    for x,y,j in cases:
        m=Model(x,y,j);e=m.events;A=F(r.randrange(0,15));d=dom(A);base=status(m.get(d));
        ds=[d,dom(0),dom(x[j],x[j])]
        for t in e:
            if t>=A:
                ds.extend([dom(A,t),dom(t)])
                for strict in (False,True):
                    for dd in m.split(A,t,strict):
                        if dd is None:empty+=1
                        else:ds.append(dd)
        for d in ds:
            gs,ss=independent(x,y,j,d);assert gs=={g for _,g,s in m.pieces(d)} and ss==m.get(d);checks+=1
        # Brute over endpoints and every open cell's representative (including domain start).
        z=sorted({A,*[t for t in e if t>=A]}); ts=set(z)
        ts.update((a+b)/2 for a,b in zip(z,z[1:]));ts.add(z[-1]+1)
        best=m.choose(A,base);gains=[]
        for t in ts:
            for strict in (False,True):
                a,b=m.split(A,t,strict)
                if a is None or b is None:continue
                aa=status(independent(x,y,j,a)[1]);bb=status(independent(x,y,j,b)[1]);u=len(new(aa,base));v=len(new(bb,base));gains.append((min(u,v),max(u,v)));split_checks+=1
        if best is not None:assert (-best[0][0],-best[0][1])==max(gains)
        else:assert not gains or max(gains)==(0,0)
        fixtures+=1
    q={'cases':fixtures,'independent_affine_pivot_domain_checks':checks,'candidate_and_open_cell_split_checks':split_checks,'empty_splits_rejected':empty,'seed':20261211,'status':'PASS'}
    Path(out).write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print(json.dumps(q))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',required=True);main(a.parse_args().out)
