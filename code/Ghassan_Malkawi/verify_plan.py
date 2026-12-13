#!/usr/bin/env python3
import json,sys,hashlib
from pathlib import Path
from plan import plan_batch,req
from verify_certificate import read,keys

def main():
    try:
        req(len(sys.argv)==2,'Usage: verify_plan.py downloaded_plan.json');p=Path(sys.argv[1]);req(p.stat().st_size<=16*1024*1024,'record exceeds limit');raw=p.read_bytes();record=read(raw);keys(record,['baseline','plan'],'planning record');exp=plan_batch(record['baseline']);req(json.dumps(exp,sort_keys=True)==json.dumps(record['plan'],sort_keys=True),'conditional plan mismatch');print(json.dumps({'status':'PASS','actions':len(exp['actions']),'sha256':hashlib.sha256(raw).hexdigest(),'source_truth_verified':False}));return 0
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e)}));return 1
if __name__=='__main__':sys.exit(main())
