"""Public-input adapter for the locked R75-P3 replay; no third-party data redistribution."""
import argparse,calendar,hashlib,json,zipfile,csv,math,itertools
from pathlib import Path
from decimal import Decimal
from fractions import Fraction as F
from collections import Counter,defaultdict
import pandas as pd,numpy as np
from dual import sweep,brute
p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
# Public adapter: obtain the original ATAMOS archive from DOI 10.5281/zenodo.18317131,
# extract locally without changing member bytes, and pass the directory containing ATAMOS/.
# No private Drive links or third-party raw files are distributed.
manifest=pd.read_csv(Path(__file__).parent/'atamos_member_sha256.csv',dtype=str);assert len(manifest)==13
raw={};checks=[]
for r in manifest.itertuples():
 b=(a.inputs/r.member).read_bytes()
 h=hashlib.sha256(b).hexdigest();assert h==r.sha256,(r.member,h)
 raw[r.member]=b;checks.append(dict(member=r.member,bytes=len(b),sha256=h))
import io
meta=pd.read_csv(io.BytesIO(raw['ATAMOS/Electric_information_ATAMOS.csv']),sep=';',dtype=str)
roster={};daily={};aud=[]
for r in meta.to_dict('records'):
 name=r['Name']; group=r['System Technology PV']; cap=int(r['Nominal Capacity Installed (W)']); label=name.replace(' ','_'); member=f'ATAMOS/{label}/{label}.csv';assert member in raw
 roster.setdefault(group,[]).append((name,cap));d=pd.read_csv(io.BytesIO(raw[member]),sep=';',usecols=['Fecha','Pmpp (W)'],dtype=str,keep_default_na=False)
 time=pd.to_datetime(d.Fecha,format='%Y-%m-%d %H:%M:%S',errors='raise');expected=pd.date_range('2023-01-01','2023-12-31 23:55',freq='5min');assert np.array_equal(time.to_numpy(),expected.to_numpy()),name
 z=pd.to_numeric(d['Pmpp (W)'],errors='coerce');v=np.isfinite(z)&(z>=0); day={}
 for k in range(365):
  sl=slice(k*288,(k+1)*288)
  if v.iloc[sl].all():
   # exact rational source tokens, not binary float
   day[expected[k*288].normalize()]=F(sum((Decimal(x) for x in d['Pmpp (W)'].iloc[sl]),Decimal(0)))/cap
 daily[name]=day;aud.append(dict(group=group,name=name,capacity_W=cap,metadata_interval=r['Time Interval (min)'],source_rows=len(d),finite_nonnegative=int(v.sum()),negative=int((z<0).sum()),complete_days=len(day)))
for g in roster:roster[g].sort()
calendarrows=[];panels={}
for group,rr in sorted(roster.items()):
 for month in pd.period_range('2023-01','2023-12',freq='M'):
  ds=pd.date_range(month.start_time,month.end_time.normalize()); eligible=[d for d in ds if all(d in daily[n] for n,c in rr)];ok=len(eligible)==len(ds)
  calendarrows.append(dict(group=group,month=str(month),n=len(rr),days=len(ds),common_complete_days=len(eligible),complete=int(ok)))
  if ok:panels[group,month]=[[daily[n][d] for n,c in rr] for d in ds]
# Exact independent subset witness. For a group to be feasible, there must be a pivot r in it that can attain
# m >= max lower and m <= min(U_r, min(U_j/c in group)); excluded lower must be strictly < c*m.
c=t=F(19,20)
def status(A,U,Y):
 J=len(A); maxA=max(A); possible=[]
 for mask in range(1,1<<J):
  T=[j for j in range(J) if mask>>j&1];outside=max((A[j] for j in range(J) if not mask>>j&1),default=F(-1))
  for r in T:
   v=[U[j]/c for j in T if U[j] is not None]+([U[r]] if U[r] is not None else [])
   if not v or (min(v)>=maxA and c*min(v)>outside):possible.append(T);break
 assert possible
 out=[]
 for i in range(J):
  signs=set()
  for T in possible:
   Q=[j for j in T if j!=i]
   if not Q or sum(Y[j] for j in Q)==0:signs.add(3);break
   signs.add(1 if Y[i]*len(Q)<t*sum(Y[j] for j in Q) else 2)
  out.append(next(iter(signs)) if len(signs)==1 else (3 if 3 in signs else 0))
 return tuple(out)
def point(X,Y):
 S=[j for j,x in enumerate(X) if x>=c*max(X)];out=[]
 for i,y in enumerate(Y):
  Q=[j for j in S if j!=i];s=sum(Y[j] for j in Q)
  out.append(3 if not Q or s==0 else (1 if y*len(Q)<t*s else 2))
 return tuple(out)
# P3: same frozen masks, thresholds and roster. Compare point methods with
# exactly the same three acquired records as their corresponding certificate.
counts=defaultdict(Counter); transitions=defaultdict(Counter); qa=Counter(); base=[]
def rec(g,m,policy,method,truth,flags):
 for x,y in zip(truth,flags):counts[g,str(m),policy,method][x,y]+=1
for (g,m),X in sorted(panels.items()):
 if (g,m+1) not in panels:continue
 J=len(X[0]);n=len(X);full=[sum(r[j] for r in X) for j in range(J)];Y=[sum(r[j] for r in panels[g,m+1]) for j in range(J)];truth=point(full,Y);assert truth==status(full,full,Y);base.append((g,str(m),J,truth.count(1),truth.count(2),truth.count(3)))
 for targets in itertools.combinations(range(J),2):
  for start in range(n-2):
   qa['masks']+=1;qa['opportunities']+=J
   observed=[[None if j in targets and start<=d<start+3 else x for j,x in enumerate(row)] for d,row in enumerate(X)]
   A=[sum(row[j] for row in observed if row[j] is not None) for j in range(J)];U=[None if j in targets else A[j] for j in range(J)];est=[A[j]*F(n,n-3) if j in targets else A[j] for j in range(J)]
   def checked(aa,uu):
    f=status(aa,uu,Y); s=tuple(z[0] for z in sweep(aa,uu,Y,Y,c,t));assert f==s;qa['focus_parity']+=J;return f
   initial=checked(A,U);rec(g,m,'none','certificate',truth,initial);rec(g,m,'none','mean_point',truth,point(est,Y));rec(g,m,'none','zero_point',truth,point(A,Y))
   forecast={}
   for j in targets:
    aa=A.copy();uu=U.copy();aa[j]=uu[j]=est[j];forecast[j]=checked(aa,uu)
   policies={'fixed_first':min(targets),'low_retained_first':min(targets,key=lambda j:(A[j],j)),'mean_scenario_total_first':max(targets,key=lambda j:(sum(x in (1,2) for x in forecast[j]),-j)),'mean_scenario_below_first':max(targets,key=lambda j:(forecast[j].count(1),sum(x in (1,2) for x in forecast[j]),-j))}
   for policy,j in policies.items():
    k=next(q for q in targets if q!=j); aa=A.copy(); uu=U.copy(); aa[j]+=sum(X[d][j] for d in range(start,start+3));uu[j]=aa[j];assert aa[j]==full[j]
    cert=checked(aa,uu);assert all(v not in (1,2) or v==x for x,v in zip(truth,cert));rec(g,m,policy,'certificate',truth,cert)
    pp=aa.copy();pp[k]=est[k];variants={'mean_point':point(pp,Y),'zero_point':point(aa,Y)}
    complete=[q for q in range(J) if q!=k]; h=sum(X[d][q] for d in range(start,start+3) for q in complete); r=sum(X[d][q] for d in range(n) if not start<=d<start+3 for q in complete)
    assert r>0; peer=aa.copy();peer[k]+=aa[k]*h/r;variants['peer_ratio_point']=point(peer,Y)
    for name,flags in variants.items():
     rec(g,m,policy,name,truth,flags)
     for x,f,v in zip(truth,cert,flags):
      transitions[g,str(m),policy,name][x,f,v]+=1
      if f in (1,2):assert v==f;qa['admissible_point_agreements']+=1
    qa['matched_policy_masks']+=1
# Historical private P2 per-pair tables are not redistributed. The public replay
# retains source-member, independent solver, certificate and point-agreement checks.
assert qa['opportunities']==4293 and len(base)==7

def write(name,rows):
 with (a.out/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
write('source_member_hashes.csv',checks)
write('pair_counts.csv',[dict(group=g,month=m,policy=p,method=q,truth=x,output=y,count=v) for (g,m,p,q),cc in sorted(counts.items()) for (x,y),v in sorted(cc.items())])
write('matched_status_transitions.csv',[dict(group=g,month=m,policy=p,method=q,truth=x,certificate=f,point=v,count=n) for (g,m,p,q),cc in sorted(transitions.items()) for (x,f,v),n in sorted(cc.items())])
agg=defaultdict(Counter)
for (g,m,p,q),cc in counts.items():
 for gg,mm in [(g,m),(g,'ALL'),('ALL','ALL')]:agg[gg,mm,p,q].update(cc)
rows=[]
for (g,m,p,q),cc in sorted(agg.items()):
 N=sum(cc.values()); issued=sum(v for (x,y),v in cc.items() if y in (1,2)); wrong=sum(v for (x,y),v in cc.items() if y in (1,2) and x!=y); b=sum(v for (x,y),v in cc.items() if x==1); cb=cc[1,1]
 rows.append(dict(group=g,month=m,policy=p,method=q,budget=0 if p=='none' else 3,opportunities=N,issued=issued,wrong=wrong,withheld=N-issued,true_below=b,correct_below=cb,coverage_pct=f'{100*issued/N:.6f}',below_recall_pct=f'{100*cb/b:.6f}' if b else '',disagreement_pct_issued=f'{100*wrong/issued:.6f}' if issued else ''))
write('metrics.csv',rows)
qa.update({'member_hashes_verified':13,'pairs':len(base),'source_rows':sum(x['source_rows'] for x in aud),'eligible_group_months':len(panels)})
(a.out/'QA.json').write_text(json.dumps(dict(qa),indent=2,sort_keys=True)+'\n');print(dict(qa));print(pd.DataFrame(rows).query('group=="ALL" and month=="ALL"').to_string(index=False))
