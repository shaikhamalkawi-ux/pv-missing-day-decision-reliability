"""Verify exact reciprocal-peer witnesses at critical radius and selected stresses.
Checks finite constructed cases; analytic universal claim rests on Proposition P.3.
"""
from fractions import Fraction as F
from itertools import product
import json
cases=0; tests=0; witness_tests=0
for ma,mb,t in product([F(1),F(3,2),F(5),F(100)], [F(1),F(3,2),F(5),F(100)], [F(1,5),F(1,2),F(19,20),F(99,100)]):
    M=max(ma,mb); mc=M/2; delta=(1-t)*M/(2*t)
    def pair(z1,z2,r):
        L1=max(ma,z1-r);U1=z1+r; L2=max(mb,z2-r);U2=z2+r
        assert L1<=U1 and L2<=U2
        A='B' if U1<t*L2 else 'N' if L1>=t*U2 else 'U'
        B='B' if U2<t*L1 else 'N' if L2>=t*U1 else 'U'
        C='N' if mc>=t*(U1+U2)/2 else 'U'
        return (A,B,C)
    for r in (F(0),delta/2,delta,2*delta):
        exp=2 if r==0 else 1 if r<=delta else 0
        grid1=[max(F(0),ma-r),ma,ma+r,M+r,M+r+1,100*(M+r+1)/t]
        grid2=[max(F(0),mb-r),mb,mb+r,M+r,M+r+1,100*(M+r+1)/t]
        for z1,z2 in product(grid1,grid2):
            flags=pair(z1,z2,r);assert sum(x!='U' for x in flags)>=exp;tests+=1
        if r==0:
            flags=pair(100*M/t,100*M/t,r);assert flags[0]!='U' and flags[1]!='U' and flags[2]=='U';witness_tests+=1
        else:
            b=100*(M+r+1)/(t*(1-t));a=t*b
            for z1,z2,expect in ((a,b,('U','N','U')),(b,a,('N','U','U'))):
                assert pair(z1,z2,r)==expect;witness_tests+=1
            if r>delta:assert pair(M+r,M+r,r)==('U','U','U');witness_tests+=1
        cases+=1
print(json.dumps({'scope':'synthetic reciprocal-peer pair witnesses and sampled compatible centers only','parameter_radius_cases':cases,'sampled_pair_lower_bound_checks':tests,'constructive_witness_checks':witness_tests,'status':'PASS'},indent=2))
