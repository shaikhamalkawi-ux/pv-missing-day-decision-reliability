"""Exact margin-fragility witness reconstruction for the locked MORE-EU cohort.
Verification of previously reported results, not a new model or physical validation.
Raw input is acquired by the user from its custodian; no telemetry is exported.
Standard library only. Uses exact source decimal totals and rational thresholds.
"""
import argparse, calendar, csv, hashlib, io, json, statistics
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path

BLOB='5611277efdd581bb839ec380239846a43ebe0ba7'
J=14
CAP=F(1,10)
GRID=[F(i,40) for i in range(5)]
def read(path):
    raw=Path(path).read_bytes()
    assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==BLOB
    days={};count=0
    with localcontext() as ctx:
        ctx.prec=100
        reader=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
        head=next(reader);assert len(head)==15 and head[0]=='Timestamp'
        for row in reader:
            count+=1;assert len(row)==15
            day,clock=row[0].split();d,m,y=map(int,day.split('/'))
            day=f'{y+2000:04d}-{m:02d}-{d:02d}'
            a=days.setdefault(day,{'clock':set(),'n':0,'sum':[Decimal(0)]*J})
            a['clock'].add(clock);a['n']+=1
            for j,v in enumerate(row[1:]):
                a['sum'][j]+=Decimal(v)
    assert count==280512
    by=defaultdict(list)
    for d,a in sorted(days.items()):by[d[:7]].append((d,a))
    months={}
    for m,rows in by.items():
        y,n=map(int,m.split('-'))
        if len(rows)!=calendar.monthrange(y,n)[1] or any(a['n']!=96 or len(a['clock'])!=96 for _,a in rows):continue
        z=[[F(x) for x in a['sum']] for _,a in rows]
        assert all(x>=0 for r in z for x in r)
        months[m]=z
    assert len(months)==79
    return months, len(by), hashlib.sha256(raw).hexdigest()

def group(v,q):
    # Cross multiplication of exact numbers; no rounding or epsilon.
    m=max(v);assert m>0
    return tuple(j+1 for j,x in enumerate(v) if x>=(1-q)*m)
def thresholds(v):
    m=max(v);assert m>0
    return [1-x/m for x in v]
def union(intervals):
    # Each interval is [lo,hi), except an included clipped cap.
    merged=[]
    for lo,hi,closed,*_ in sorted(intervals):
        if not merged or lo>merged[-1][1]:
            merged.append([lo,hi,closed]);continue
        b=merged[-1]
        if hi>b[1]:b[1]=hi;b[2]=closed
        elif hi==b[1]:b[2]|=closed
    return merged
def contains(lo,hi,cl,q):return lo<=q and (q<hi or (cl and q==hi))
def fmt(q):return str(q.numerator)+'/'+str(q.denominator)
def write_csv(p,fields,rows):
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def run(source,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    months,total_months,sha=read(source)
    bands=[];grid=[];gaps=0;checks=0;all_witness_checks=0
    for m,v in months.items():
        n=len(v);p=[[F(0)]*J]
        for row in v:p.append([x+y for x,y in zip(p[-1],row)])
        full=p[-1];t0=thresholds(full)
        ints=[];views={};direct={q:[False]*7 for q in GRID}
        for d in range(1,8):
            assert n-d>=10
            for s in range(n-d+1):
                gaps+=1
                ret=[full[j]-(p[s+d][j]-p[s][j]) for j in range(J)]
                views[d,s]=ret;t1=thresholds(ret)
                for j,(a,b) in enumerate(zip(t0,t1)):
                    lo=min(a,b);hi=max(a,b)
                    if lo==hi or lo>CAP or hi<=0:continue
                    cl=hi>CAP
                    hi=min(CAP,hi)
                    if lo<hi or (lo==hi and cl):ints.append((lo,hi,cl,d,s,j))
                for q in GRID:
                    direct[q][d-1]|=group(full,q)!=group(ret,q)
        for L in range(1,8):
            fam=union([z for z in ints if z[3]<=L])
            for q in GRID:
                seen=any(contains(*b,q) for b in fam)
                expected=any(direct[q][:L])
                assert seen==expected,(m,L,q)
                grid.append({'month':m,'q_fraction':fmt(q),'max_gap_days':L,'fragile':int(seen)})
                checks+=1
        fam=union(ints)
        for ix,(lo,hi,cl) in enumerate(fam,1):
            q=(lo+hi)/2
            witnesses=[(d,s,j) for a,b,cc,d,s,j in ints if contains(a,b,cc,q)]
            assert witnesses
            d,s,j=min(witnesses);gf=group(full,q);gr=group(views[d,s],q)
            assert (j+1 in gf)!=(j+1 in gr)
            # Direct event-side verification against all retained gap views.
            for z,want in [(lo,True),(q,True),(hi,cl)]:
                actual=any(group(full,z)!=group(ret,z) for ret in views.values())
                assert actual==want,(m,lo,hi,cl,z,want)
                all_witness_checks+=1
            invisible=not any(contains(lo,hi,cl,q0) for q0 in GRID)
            bands.append({'month':m,'band_id':ix,'lower_q_exact':fmt(lo),'upper_q_exact':fmt(hi),'upper_included':int(cl),'lower_q_pct':float(100*lo),'upper_q_pct':float(100*hi),'width_pp':float(100*(hi-lo)),'grid_invisible':int(invisible),'witness_q_exact':fmt(q),'gap_start':f'{m}-{s+1:02d}','gap_days':d,'changed_candidate':j+1,'full_members':';'.join(map(str,gf)),'retained_members':';'.join(map(str,gr))})
    hidden=[b for b in bands if b['grid_invisible']]
    # Recompute widths from rational endpoints for all exact comparisons.
    widths=[100*(F(b['upper_q_exact'])-F(b['lower_q_exact'])) for b in hidden]
    summary={'source_git_blob':BLOB,'source_sha256':sha,'admitted_months':len(months),'source_months':total_months,'gaps':gaps,'grid_states':checks,'boundary_and_midpoint_checks':all_witness_checks,'bands':len(bands),'invisible':len(hidden),'months_with_invisible':len(set(b['month'] for b in hidden)),'median_invisible_width_pp':float(statistics.median(widths)),'ge_0_5_pp':sum(w>=F(1,2) for w in widths),'ge_1_pp':sum(w>=1 for w in widths),'mean_invisible_span_pp_per_month':float(sum(widths)/len(months)),'grid_q_5_L_3':sum(r['fragile'] for r in grid if r['q_fraction']==fmt(F(1,20)) and r['max_gap_days']==3)}
    expected={'bands':275,'invisible':175,'months_with_invisible':63,'ge_0_5_pp':69,'ge_1_pp':16,'grid_q_5_L_3':45,'grid_states':2765}
    summary['historical_match']=all(summary[k]==v for k,v in expected.items()) and round(summary['median_invisible_width_pp'],3)==.409
    summary['historical_expected']=expected
    summary['scope']='Exact source-decimal replay of existing common-gap membership sensitivity only; no new site, no downstream flag revalidation, no physical guarantee.'
    write_csv(out/'MORE_EU_exact_margin_witnesses.csv',list(bands[0]),bands)
    write_csv(out/'MORE_EU_margin_grid_states.csv',list(grid[0]),grid)
    (out/'MORE_EU_margin_QA.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('R69R1_MARGIN_RESULT',json.dumps(summary),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.out)
