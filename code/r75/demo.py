"""Reproduce the synthetic four-array example in Section 3.3 / Appendix A.3."""
import csv
from fractions import Fraction as F
from pathlib import Path
from dual import sweep, brute
LABEL = {0:'UNRESOLVED',1:'BELOW',2:'NOT BELOW',3:'HOLD'}
rows=list(csv.DictReader((Path(__file__).parent/'synthetic_intervals.csv').open()))
A=[F(r['reference_lower']) for r in rows]
U=[F(r['reference_upper']) if r['reference_upper'] else None for r in rows]
L=[F(r['evaluation_lower']) for r in rows]
V=[F(r['evaluation_upper']) if r['evaluation_upper'] else None for r in rows]
s=sweep(A,U,L,V); b,groups=brute(A,U,L,V)
assert s==b
assert s[2]==(1,F(85),F(100))
print('Synthetic example; reference and review thresholds = 0.95')
print('Feasible groups:', [''.join(rows[j]['array'] for j in g) for g in groups])
for r,(state,lo,hi),l,v in zip(rows,s,L,V):
    if state==3: interval='undefined possible reference'
    else: interval=f'{100*l/hi if hi is not None else 0} to {100*v/lo if v is not None else "unbounded"}'
    print(r['array'], LABEL[state], interval)
print('C: exact possible index envelope 80 to 94.117647...%; BELOW, without estimating D.')
