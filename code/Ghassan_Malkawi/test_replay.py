"""Synthetic regression of R83 comparison and R84 plan verification."""
import copy, json, subprocess, sys, tempfile
from pathlib import Path
from compare import compare
from plan import plan_batch
P=Path(__file__).resolve().parent
before=json.loads((P/'synthetic_batch.json').read_text())
after=json.loads((P/'synthetic_after.json').read_text())
c=compare(before,after)
assert c['relation']=='NARROWED' and c['conditional_nesting_verified']
assert c['counts']['NEW_BINARY']==2 and c['counts']['STILL_OPEN']==1
assert compare(after,before)['relation']=='WIDENED'
assert compare(before,before)['relation']=='IDENTICAL'
corrupt=copy.deepcopy(after);corrupt['results'][0]['status']='BELOW'
try:compare(before,corrupt)
except ValueError:pass
else:raise AssertionError('Tampered decision admitted')
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'record.json'
    record={'baseline':before,'plan':plan_batch(before)}
    def cli(tool,obj):
        p.write_text(json.dumps(obj),encoding='utf-8')
        return subprocess.run([sys.executable,str(P/tool),str(p)],capture_output=True,text=True)
    assert cli('compare.py',{'before':before,'after':after,'comparison':c}).returncode==0
    assert cli('verify_plan.py',record).returncode==0
    record['plan']['actions'][0]['guaranteed_new_binary_count']+=1
    assert cli('verify_plan.py',record).returncode==1
print(json.dumps({'status':'PASS','scope':'synthetic declared-domain replay','new_binary':2,'still_open':1,'comparison_and_plan_mutations':'REJECTED'}))
