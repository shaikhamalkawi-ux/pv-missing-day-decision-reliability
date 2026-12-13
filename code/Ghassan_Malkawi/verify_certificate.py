#!/usr/bin/env python3
"""Fail-closed independent replay of R80 v1.0 certificates, Python stdlib only.
Checks internal consistency, not identity, authenticity, calibration or source truth.
"""
import sys,json,re,hashlib
from fractions import Fraction as F
from pathlib import Path
from legacy_oracle import oracle
C=F(19,20)
HEADERS='System DC_kWp Reference_lower_kWh Reference_upper_kWh Evaluation_lower_kWh Evaluation_upper_kWh Focus Reference_month Evaluation_month Source Qualified'.split()
FIELDS='schema version origin focus reference_month evaluation_month thresholds confirmation inputs status reason feasible_group_count feasible_groups hold_witness peer_min_exact peer_max_exact review_bounds sufficient_focus_targets point_comparator next_actions limitations'.split()
LIMITS='Conditional on the declared nonnegative interval domain, common periods, comparable capacities and qualified source evidence. No independent calibration, fault diagnosis, missing-day reconstruction, field cost or prospective deployment claim.'
class Invalid(ValueError):pass
def req(ok,why):
    if not ok:raise Invalid(why)
def keys(x,expected,name):req(type(x) is dict and set(x)==set(expected),name+' fields')
def unique(pairs):
    d={}
    for k,v in pairs:
        req(k not in d,'duplicate JSON key: '+k);d[k]=v
    return d
def read(raw):
    req(len(raw)<=16*1024*1024,'certificate exceeds 16 MiB')
    def no_const(s):raise Invalid('invalid JSON constant: '+s)
    return json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_constant=no_const)
def label(x,cap,name):
    req(type(x) is str and 0<len(x.encode('utf-16-le'))//2<=cap and x.strip()==x and not re.search(r'[\x00-\x1f]',x),name)
def month(x):
    req(type(x) is str and re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',x,flags=re.ASCII),'invalid month format')
    y,m=map(int,x.split('-'));req(1900<=y<=2200,'month outside supported range');return y*12+m
def dec(x,name):
    req(type(x) is str and len(x)<=40 and re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.[0-9]*[1-9])?',x),name+' must be normalized nonnegative decimal');return F(x)
def enc(x):return None if x is None else [str(x.numerator),str(x.denominator)]
def rat(x):return None if x is None else F(int(x[0]),int(x[1]))
def fmt(x,n=4):
    if x is None:return '∞'
    q=10**n;k=(2*x.numerator*q+x.denominator)//(2*x.denominator);s=str(k).zfill(n+1);return s[:-n]+'.'+s[-n:] if n else s
def expected_midpoint(rows,focus):
    if any(r[j]=='' for r in rows for j in [3,5]):return None
    out=[]
    for r in rows:
        a=list(r)
        for j in [2,4]:
            q=(F(r[j])+F(r[j+1]))/2;k=0
            while 10**k%q.denominator:k+=1
            s=fmt(q,k)
            if len(s)>40:return {'status':'NOT_AVAILABLE','description':'Midpoint representation exceeds the input precision limit.'}
            a[j]=a[j+1]=s
        out.append(a)
    return {'status':oracle(out,focus)['status'],'description':'Midpoint-only comparator; not evidence or a certificate of the interval domain.'}
def verify(c):
    keys(c,FIELDS,'certificate');req(c['schema']=='R80-engineering-certificate-1.0' and c['version']=='R80 private author-review candidate','unsupported schema/version')
    req(type(c['origin']) is str and 0<len(c['origin'])<=10000,'invalid origin declaration')
    req(type(c['confirmation']) is bool,'confirmation must be Boolean');req(c['thresholds']=={'membership':'19/20','decision':'19/20'},'threshold mismatch')
    d=c['inputs'];req(type(d) is list and 2<=len(d)<=14,'2–14 input records required')
    rows=[];focuses=[]
    for i,r in enumerate(d):
        keys(r,HEADERS,'input row');label(r['System'],80,'system ID');label(r['Source'],300,'source declaration');req(r['Focus'] in ['YES','NO'] and r['Qualified'] in ['YES','NO'],'invalid focus/qualification flag');req(dec(r['DC_kWp'],'capacity')>0,'nonpositive capacity')
        for a,b in [('Reference_lower_kWh','Reference_upper_kWh'),('Evaluation_lower_kWh','Evaluation_upper_kWh')]:
            lo=dec(r[a],a);req(r[b]=='' or dec(r[b],b)>=lo,'inverted bounds')
        req(month(r['Evaluation_month'])-month(r['Reference_month'])==1,'months not adjacent');req(r['Reference_month']==c['reference_month'] and r['Evaluation_month']==c['evaluation_month'],'inconsistent months')
        if r['Focus']=='YES':focuses.append(i)
        rows.append([r[k] for k in HEADERS[:6]])
    req(len({r[0].lower() for r in rows})==len(rows),'duplicate system ID');req(len(focuses)==1 and c['focus']==rows[focuses[0]][0],'focus mismatch');f=focuses[0]
    req(type(c['feasible_group_count']) is int,'group count must be integer');req(type(c['feasible_groups']) is list,'group list required')
    exp=dict(reason=None,hold_witness=None,peer_min_exact=None,peer_max_exact=None,review_bounds=None,sufficient_focus_targets=None,point_comparator=None,limitations=LIMITS)
    if not c['confirmation'] or any(r['Qualified']!='YES' for r in d):
        exp.update(status='HOLD',feasible_group_count=0,feasible_groups=[],reason='Analyst evidence confirmation or a row-level qualification is missing.',next_actions=['Resolve source/clock/capacity/comparability qualification; do not use the decision until the gate passes.'])
    else:
        o=oracle(rows,f);gs=sorted(o['groups'],key=lambda g:sum(1<<i for i in g));exp.update(status=o['status'],feasible_group_count=len(gs),feasible_groups=[[rows[i][0] for i in g] for g in gs]);
        if o['status']=='HOLD':
            for g in gs:
                p=[i for i in g if i!=f]
                if not p or sum(F(rows[i][4])/F(rows[i][1]) for i in p)==0:
                    reason='A feasible group contains no peer after excluding the focus.' if not p else 'A feasible peer group has zero lower evaluation yield.'
                    exp.update(hold_witness=[rows[i][0] for i in g],reason=reason,next_actions=[reason,'Qualify reference-month totals/bounds and positive evaluation lower bounds of the possible peer group; rerun. No claim that a single retrieval is sufficient.']);break
            req(exp['hold_witness'] is not None,'oracle HOLD witness not found')
        else:
            lo,hi=rat(o['lower']),rat(o['upper']);bmin,bmax=rat(o['bmin']),rat(o['bmax']);cap=F(rows[f][1]);below=C*bmin*cap;notbelow=None if bmax is None else C*bmax*cap
            exp.update(peer_min_exact=o['bmin'],peer_max_exact=o['bmax'],review_bounds={'lower_percent':fmt(lo),'upper_percent':fmt(hi),'exact_lower_percent':enc(lo),'exact_upper_percent':enc(hi)},sufficient_focus_targets={'below_strict_upper_kWh':enc(below),'not_below_inclusive_lower_kWh':enc(notbelow),'below_display':fmt(below),'not_below_display':fmt(notbelow)},point_comparator=expected_midpoint(rows,f))
            if o['status']=='BELOW':act=['Review the recorded-channel relative performance under the stated domain. This is not a fault diagnosis.']
            elif o['status']=='NOT_BELOW':act=['Close this threshold review for the admitted domain; no inference about physical health.']
            else:act=[f'With peer bounds unchanged, a qualified focus evaluation upper bound strictly below {fmt(below)} kWh is sufficient for BELOW (display rounded; use the exact rational threshold in the JSON).','No finite sufficient NOT BELOW focus-lower target while a feasible peer upper mean is unbounded; first qualify relevant peer upper bounds.' if notbelow is None else f'With peer bounds unchanged, a qualified focus lower bound at or above {fmt(notbelow)} kWh is sufficient for NOT BELOW (display rounded; exact rational threshold in JSON).','Retrieve supported counter endpoints or justified interval bounds for the focus and uncertain peers. Never invent a missing-day allocation. Re-run the same gate.']
            exp['next_actions']=act
    for k,v in exp.items():req(type(c[k]) is type(v) and c[k]==v,'inconsistent '+k)
    return {'status':'PASS','decision':c['status'],'focus':c['focus'],'group_count':c['feasible_group_count'],'source_truth_verified':False,'authentication_verified':False}
def main():
    try:
        req(len(sys.argv)==2,'Usage: python verify_certificate.py certificate.json');p=Path(sys.argv[1]);req(p.stat().st_size<=16*1024*1024,'certificate exceeds 16 MiB');raw=p.read_bytes();r=verify(read(raw));r['sha256']=hashlib.sha256(raw).hexdigest();print(json.dumps(r,ensure_ascii=False));return 0
    except Exception as e:print(json.dumps({'status':'REJECT','reason':str(e),'source_truth_verified':False},ensure_ascii=True));return 1
if __name__=='__main__':sys.exit(main())
