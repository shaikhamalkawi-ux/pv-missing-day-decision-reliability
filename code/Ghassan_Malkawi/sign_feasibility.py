"""Independent exact linear-inequality audit, no arrangement/sweep code imported.
Uses Fourier--Motzkin elimination with strict inequalities on clipped branches.
Checks complete attainable status sets, not merely archived witnesses.
"""
from fractions import Fraction as F
from itertools import combinations, product
from collections import Counter
c=F(19,20); BINARY={'BELOW','NOT_BELOW'}
def require(b,msg):
    if not b: raise ValueError(msg)
def sumv(xs,d):return tuple(sum((x[k] for x in xs),F(0)) for k in range(d+1))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def neg(a):return tuple(-x for x in a)
def sub(a,b):return add(a,neg(b))
def mul(a,b):return tuple(x*b for x in a)
def const(a,d):return (F(0),)*d+(F(a),)
# Constraint (v,strict) means v[:d] @ x + v[d] >=0 or >0.
def reduce(C):
    out={}
    for v,s in C:
        lead=next((abs(x) for x in v[:-1] if x),None)
        if lead is None:
            if v[-1]<0 or (s and v[-1]==0):return None
            continue
        v=tuple(x/lead for x in v);key=v[:-1];old=out.get(key)
        if old is None or v[-1]<old[0] or (v[-1]==old[0] and s):out[key]=(v[-1],s)
    return [(k+(v,),s) for k,(v,s) in out.items()]
def feasible(C,d):
    C=reduce(C)
    if C is None:return False
    for j in range(d):
        pos=[(v,s) for v,s in C if v[0]>0];negv=[(v,s) for v,s in C if v[0]<0];zero=[(v[1:],s) for v,s in C if v[0]==0]
        C=reduce(zero+[(add(mul(p[1:],-n[0]),mul(n[1:],p[0])),sp or sn) for p,sp in pos for n,sn in negv])
        if C is None:return False
    return True

def groups(rows):
    """Pivot feasibility, using one-dimensional strict inequality elimination."""
    n=len(rows);L=[F(x[2])/F(x[1]) for x in rows];U=[None if x[3]=='' else F(x[3])/F(x[1]) for x in rows];G=[]
    for k in range(1,n+1):
        for T in combinations(range(n),k):
            for p in T:
                C=[((F(1),-max(L)),False)]
                if U[p] is not None:C.append(((F(-1),U[p]),False))
                for j in range(n):
                    if j in T and U[j] is not None:C.append(((-c,U[j]),False))
                    elif j not in T:C.append(((c,-L[j]),True))
                if feasible(C,1):G.append(T);break
    return G

def status_vectors(rows,G,selected,r,stats):
    d=len(selected);n=len(rows);domains=[(F(x[4])/F(x[1]),None if x[5]=='' else F(x[5])/F(x[1])) for x in rows];opts=[]
    for i,(l,u) in enumerate(domains):
        lv=const(l,d);uv=None if u is None else const(u,d)
        if i not in selected:opts.append([(lv,uv,[])]);continue
        zv=tuple(F(j==selected.index(i)) for j in range(d))+(F(0),);zm=sub(zv,const(r,d));zp=add(zv,const(r,d))
        los=[(lv,[(sub(lv,zm),False)]),(zm,[(sub(zm,lv),False)])]
        his=[(zp,[])] if uv is None else [(uv,[(sub(zp,uv),False)]),(zp,[(sub(uv,zp),False)])]
        opts.append([(a,b,[(zv,False),(sub(b,a),False)]+aa+bb) for (a,aa),(b,bb) in product(los,his)])
    results=set()
    for choice in product(*opts):
        domain=[v for a,b,C in choice for v in C]
        if not feasible(domain,d):continue
        stats['nonempty_clipping_branches']+=1
        pred=[];keys={}
        def register(v,s):
            if not any(v[:-1]):return bool(v[-1]>0 if s else v[-1]>=0)
            k=(v,s)
            if k not in keys:keys[k]=len(pred);pred.append(k)
            return ('predicate',keys[k])
        expr=[]
        for f in range(n):
            defined=[];below=[];notbelow=[]
            for g in G:
                P=[i for i in g if i!=f]
                if not P:defined.append(False);continue
                lo=sumv([choice[i][0] for i in P],d);defined.append(register(lo,True))
                below.append(False if choice[f][1] is None else register(sub(mul(lo,c/len(P)),choice[f][1]),True))
                notbelow.append(False if any(choice[i][1] is None for i in P) else register(sub(choice[f][0],mul(sumv([choice[i][1] for i in P],d),c/len(P))),False))
            expr.append((defined,below,notbelow))
        def rec(k,C,vals):
            if k==len(pred):
                def yes(a):return all(v if isinstance(v,bool) else vals[v[1]] for v in a)
                results.add(tuple('HOLD' if not yes(D) else 'BELOW' if yes(B) else 'NOT_BELOW' if yes(N) else 'UNRESOLVED' for D,B,N in expr));stats['feasible_boolean_patterns']+=1;return
            v,s=pred[k]
            for truth,cl in [(True,(v,s)),(False,(neg(v),not s))]:
                stats['linear_feasibility_checks']+=1
                if feasible(C+[cl],d):rec(k+1,C+[cl],vals+[truth])
        rec(0,domain,[])
    require(bool(results),'empty status set')
    return results
