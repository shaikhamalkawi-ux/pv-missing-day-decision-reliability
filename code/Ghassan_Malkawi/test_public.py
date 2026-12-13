"""Standalone synthetic integration test of the public distribution."""
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import json
from verify_batch import replay
from uncertain_plan import plan_batch, plan_rows, status_direct
from budget_plan import plan_batch as exact_plan
from sign_feasibility import groups,status_vectors
from scalar_query import Model,dom,status,new
from counter_bounds import counter_bounds,intersect_daily
b=json.loads(Path(__file__).with_name('synthetic_batch.json').read_text())
assert len(replay(b))==3
rows=[[r[k] for k in ['System','DC_kWp','Reference_lower_kWh','Reference_upper_kWh','Evaluation_lower_kWh','Evaluation_upper_kWh']] for r in b['inputs']]
G=groups(rows); assert G==[(0,1)]
base=status_direct(rows,G);assert base==['UNRESOLVED']*3
stats=Counter();actions=0
for rad in [F(0),F(1),F(50,19),F(3)]:
    p=plan_batch(b,rad,2);expected=2 if rad==0 else 1 if rad<=F(50,19) else 0
    assert p['budget_summary'][2]['optimal_guaranteed_new_binary_count']==expected
    pair=next(a for a in p['actions'] if a['recover']==['A','B'])
    assert len(pair['always_resolved_systems'])==(2 if rad==0 else 0)
    for a in p['actions']:
        sel=tuple(p['systems'].index(k) for k in a['recover']);g=status_vectors(rows,G,sel,rad,stats)
        assert g=={tuple(x['statuses']) for x in a['outcomes']};actions+=1
assert exact_plan(b,2)['budget_summary'][2]['optimal_guaranteed_new_binary_count']==2
m=Model((80,100,90),(80,100,90),0);a=F(80);base=status(m.get(dom(a)));best=m.choose(a,base)
assert -best[0][0]==2 and len(new(best[3],base)&new(best[4],base))==1
assert counter_bounds(100,120,F(1,10),F(1,10),2,F(1,1000))==(F(19799,1000),F(20201,1000))
assert intersect_daily(19,None,counter_bounds(100,120,0,0,2,0))==(F(20),F(20))
print(json.dumps({'status':'PASS','scope':'synthetic-only integration','complete_status_set_action_checks':actions,'linear_feasibility_checks':stats['linear_feasibility_checks']},indent=2))
