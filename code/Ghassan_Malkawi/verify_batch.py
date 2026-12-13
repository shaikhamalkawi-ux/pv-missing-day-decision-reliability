#!/usr/bin/env python3
"""Reconstruct all R80 certificates from compact R82 record; verify each with R81.
No authentication, source inspection, joint attainability or field-validation claim.
"""
import sys,json,hashlib
from pathlib import Path
from verify_certificate import read,verify,req,keys,HEADERS,LIMITS,FIELDS
SCHEMA='R82-all-system-review-1.0'
SCOPE='Separate conditional leave-focus-out reviews on the same declared cohort and months. Counts are not independent observations, joint attainability, physical fault diagnosis, or site-level certification. Sufficient focus targets assume unchanged peer bounds. Source declarations and confirmation are analyst-provided.'
STATES=['BELOW','NOT_BELOW','UNRESOLVED','HOLD']
COMMON='schema version origin reference_month evaluation_month thresholds confirmation inputs feasible_group_count feasible_groups limitations'.split()
RECORD='schema origin reference_month evaluation_month thresholds confirmation inputs feasible_group_masks results counts scope'.split()
ROW=[h for h in HEADERS if h!='Focus']
RESULT=[h for h in FIELDS if h not in COMMON]
def replay(b):
    keys(b,RECORD,'batch');req(b['schema']==SCHEMA and b['scope']==SCOPE,'unsupported schema or scope')
    req(type(b['confirmation']) is bool,'confirmation must be Boolean')
    d=b['inputs'];req(type(d) is list and 2<=len(d)<=14,'2–14 shared rows required')
    for row in d:keys(row,ROW,'shared row');req(type(row['System']) is str,'system ID must be string')
    ids=[r['System'] for r in d];req(len({x.lower() for x in ids})==len(ids),'duplicate system ID')
    masks=b['feasible_group_masks'];req(type(masks) is list and len(masks)<2**len(ids),'invalid mask list')
    req(all(type(m) is int and 0<m<2**len(ids) for m in masks),'invalid group mask')
    req(masks==sorted(set(masks)),'masks not in unique canonical order')
    groups=[[name for i,name in enumerate(ids) if m&(1<<i)] for m in masks]
    results=b['results'];req(type(results) is list and len(results)==len(ids),'one result required per system')
    counts=dict.fromkeys(STATES,0);certs=[]
    for i,(res,focus) in enumerate(zip(results,ids,strict=True)):
        keys(res,RESULT,'focus result');req(res['focus']==focus,'missing, repeated or reordered focus')
        c={'schema':'R80-engineering-certificate-1.0','version':'R80 private author-review candidate',**{k:b[k] for k in ['origin','reference_month','evaluation_month','thresholds','confirmation']},'inputs':[{**r,'Focus':'YES' if j==i else 'NO'} for j,r in enumerate(d)],'feasible_group_count':len(groups),'feasible_groups':groups,'limitations':LIMITS,**res}
        verify(c);counts[c['status']]+=1;certs.append(c)
    keys(b['counts'],STATES,'counts');req(all(type(v) is int for v in b['counts'].values()) and b['counts']==counts,'incorrect count summary')
    return certs

def main():
    try:
        req(len(sys.argv) in [2,5],'Usage: python verify_batch.py record.json [--extract FOCUS output.json]')
        p=Path(sys.argv[1]);req(p.stat().st_size<=16*1024*1024,'batch exceeds 16 MiB');raw=p.read_bytes();b=read(raw);certs=replay(b)
        if len(sys.argv)==5:
            req(sys.argv[2]=='--extract','unknown argument');matches=[c for c in certs if c['focus']==sys.argv[3]];req(len(matches)==1,'unknown focus ID')
            # Exclusive creation: never overwrite an existing certificate or the batch itself.
            with Path(sys.argv[4]).open('x',encoding='utf-8') as f:json.dump(matches[0],f,ensure_ascii=False,indent=2);f.write('\n')
        print(json.dumps({'status':'PASS','systems':len(certs),'counts':b['counts'],'sha256':hashlib.sha256(raw).hexdigest(),'source_truth_verified':False,'authentication_verified':False},ensure_ascii=False));return 0
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e),'source_truth_verified':False},ensure_ascii=True));return 1
if __name__=='__main__':sys.exit(main())
