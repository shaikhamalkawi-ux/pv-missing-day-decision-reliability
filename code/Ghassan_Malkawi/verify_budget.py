#!/usr/bin/env python3
"""Strict independent-of-browser replan of a saved budget record."""
import sys,json,hashlib
from pathlib import Path
from budget_plan import plan_batch,ResourceHold
from verify_certificate import read,req,keys

def main():
    try:
        req(len(sys.argv)==2,'Usage: python verify_budget.py downloaded.json');p=Path(sys.argv[1]);req(p.stat().st_size<=16*1024*1024,'record exceeds 16 MiB');raw=p.read_bytes();obj=read(raw);keys(obj,['baseline','plan'],'record');req(type(obj['plan']) is dict,'plan must be object');budget=obj['plan'].get('budget');req(type(budget) is int,'budget must be integer');expected=plan_batch(obj['baseline'],budget)
        # Canonical JSON distinguishes booleans from integers, unlike Python ==.
        def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))
        req(canon(expected)==canon(obj['plan']),'plan does not match exact replay');print(json.dumps({'status':'PASS','sha256':hashlib.sha256(raw).hexdigest(),'actions':len(expected['actions']),'source_truth_verified':False,'authentication_verified':False}));return 0
    except ResourceHold as e:print(json.dumps({'status':'RESOURCE_HOLD','reason':str(e),'optimality_claim':False}));return 2
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e)}));return 1
if __name__=='__main__':sys.exit(main())
