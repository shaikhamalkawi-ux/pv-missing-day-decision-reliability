"""Public scalar event kernel extracted from R100. Fixed c=t=19/20.
No measured data, source paths, or private replay outputs included.
Status encoding: BELOW=1, NOT_BELOW=2, HOLD=4, UNRESOLVED=0 after status().
Inputs are nonnegative integer or rational values; one unknown reference total.
"""
from fractions import Fraction as F
B=1; N=2; H=4; c=F(19,20)
def group(v):
    m=max(v);return tuple(i for i,x in enumerate(v) if 20*x>=19*m)
def labels(g,y):
    s=sum(y[i] for i in g);n=len(g);return tuple(H if n-(i in g)==0 or s-(v if i in g else 0)==0 else B if 20*v*(n-(i in g))<19*(s-(v if i in g else 0)) else N for i,v in enumerate(y))
def binary(a):return a in (B,N)
def comb(a,b):return tuple(x|y for x,y in zip(a,b))
def uni(v):
    a=(0,)*len(v[0])
    for b in v:a=comb(a,b)
    return a
def status(b):return tuple(H if x&H else x if binary(x) else 0 for x in b)
def new(a,b):return {i for i,(x,y) in enumerate(zip(a,b)) if binary(x) and not binary(y)}
# Interval: lower, lower-inclusive, upper (None = infinity), upper-inclusive.
def dom(l,u=None,lc=True,uc=True):return (l,lc,u,uc if u is not None else False)
def intersection(a,b):
    l,lc,u,uc=a;L,LC,U,UC=b
    if L>l:l,lc=L,LC
    elif L==l:lc=lc and LC
    if u is None or (U is not None and U<u):u,uc=U,UC
    elif u==U and u is not None:uc=uc and UC
    if u is not None and (l>u or (l==u and not(lc and uc))):return None
    return l,lc,u,uc
def contains(d,x):return (x>d[0] or (x==d[0] and d[1])) and (d[2] is None or x<d[2] or (x==d[2] and d[3]))
class Model:
    def __init__(self,x,y,j):
        self.x=x;self.y=y;self.j=j;K=[i for i in range(len(x)) if i!=j];M=max(x[i] for i in K)
        self.events=sorted({F(0),c*M,*[F(x[i])/c for i in K]});self.cells=[]
        for k,t in enumerate(self.events):
            u=self.events[k+1] if k+1<len(self.events) else None
            self.cells.append((dom(t,t),*self.at(t)));self.cells.append((dom(t,u,False,False),*self.at((t+u)/2 if u is not None else t+1)))
        # Independent representation: feasible groups from symbolic prefix inequalities.
        E=sorted([i for i in K if x[i]>=c*M],key=lambda i:(-x[i],i));self.symbol=[]
        for k in range(len(E)+1):
            for take in (False,True):
                g=tuple(sorted(E[:k]+([j] if take else [])))
                if not g:continue
                d=dom(c*M) if take else intersection(dom(0),dom(0,c*M,uc=False))
                if d is None:continue
                for i in E:
                    d=intersection(d,dom(0,F(x[i])/c) if i in g else dom(F(x[i])/c,lc=False))
                    if d is None:break
                if d is not None:self.symbol.append((d,g,labels(g,y)))
    def at(self,t):
        a=list(self.x);a[self.j]=t;g=group(a);return g,labels(g,self.y)
    def pieces(self,d):return [(dd,g,s) for a,g,s in self.cells if (dd:=intersection(a,d)) is not None]
    def get(self,d,qa=None):
        p=self.pieces(d);assert p;g={g for a,g,s in p};v=uni([s for a,g,s in p]);q=[(g,s) for a,g,s in self.symbol if intersection(a,d) is not None]
        assert g=={g for g,s in q} and v==uni([s for g,s in q])
        if qa is not None:qa['symbolic_group_domain_checks']+=1
        return v
    def split(self,A,t,strict):return intersection(dom(A),dom(0,t,uc=not strict)),intersection(dom(A),dom(t,lc=strict))
    def choose(self,A,base):
        p=self.pieces(dom(A));ss=[s for d,g,s in p];pre=[];v=(0,)*len(base)
        for s in ss:v=comb(v,s);pre.append(v)
        suf=[None]*len(ss);v=(0,)*len(base)
        for k in range(len(ss)-1,-1,-1):v=comb(v,ss[k]);suf[k]=v
        best=None
        for k in range(1,len(p)):
            t,strict=p[k][0][:2];l,r=self.split(A,t,strict)
            if l is None or r is None:continue
            sl,sr=status(pre[k-1]),status(suf[k]);a,b=len(new(sl,base)),len(new(sr,base));key=(-min(a,b),-max(a,b),t,not strict)
            if best is None or key<best[0]:best=key,l,r,sl,sr
        return best

def estimate(v,j,s,A):
    z=[sum(row)-row[j] for row in v];ratio=lambda k:F(v[k][j],z[k]) if 0<=k<len(v) and z[k]>0 else None
    a,b=ratio(s-1),ratio(s+3)
    if a is None and b is None:return None
    if a is None:a=b
    if b is None:b=a
    return A+sum(z[s+k-1]*(a*F(4-k,4)+b*F(k,4)) for k in (1,2,3))
def confidence(g,y,i):
    p=[y[k] for k in g if k!=i];return abs(F(y[i]*len(p),sum(p))-c) if p and sum(p)>0 else None
