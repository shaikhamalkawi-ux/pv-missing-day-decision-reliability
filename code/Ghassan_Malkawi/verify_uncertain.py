#!/usr/bin/env python3
"""Strict replay of R86 plan record; no authentication claim."""
from pathlib import Path
from fractions import Fraction as F
import sys,json,hashlib
from verify_certificate import read,req,keys
from uncertain_plan import plan_batch,ResourceHold

def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))
def main():
    try:
        req(len(sys.argv)==2,'Usage: python verify_uncertain.py record.json');p=Path(sys.argv[1]);req(p.stat().st_size<=16*1024*1024,'record exceeds 16 MiB');raw=p.read_bytes();obj=read(raw);keys(obj,['baseline','plan'],'record');plan=obj['plan'];req(type(plan) is dict,'plan must be object');v=plan['radius_kWh_per_kWp'];req(type(v) is list and len(v)==2 and all(type(x) is str for x in v),'invalid exact radius');r=F(int(v[0]),int(v[1]));expected=plan_batch(obj['baseline'],r,plan['budget']);req(canon(expected)==canon(plan),'plan does not match exact replay');print(json.dumps({'status':'PASS','sha256':hashlib.sha256(raw).hexdigest(),'actions':len(expected['actions']),'source_truth_verified':False,'authentication_verified':False}));return 0
    except ResourceHold as e:print(json.dumps({'status':'RESOURCE_HOLD','reason':str(e),'optimality_claim':False}));return 2
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e)}));return 1
if __name__=='__main__':sys.exit(main())
