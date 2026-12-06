from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal
from collections import Counter,defaultdict
from itertools import product
import hashlib,csv,json,datetime as dt,calendar
from dual import sweep
P=Path(__file__).resolve().parent; ROOT=P.parent; O=ROOT/'original'; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
SITES=['Al_Ain_UAE','Madrid_Spain']; b=F(19,20); GRID=[(b,b,3),(F(9,10),b,3),(F(39,40),b,3),(b,F(9,10),3),(b,b,1),(b,b,7)]; SCALE=100000
POL=['initial','reference_first','evaluation_first','all_restored'];STATUS={0:'UNRESOLVED',1:'BELOW',2:'NOT BELOW',3:'HOLD'}
FIELDS=['opportunities','truth_defined','truth_below','issued','wrong','correct_below','BELOW','NOT BELOW','UNRESOLVED','HOLD']; q=Counter(); sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
manifest=json.loads((O/'FILE_MANIFEST.json').read_text())
for name,info in manifest.items():
 assert sha(O/name)==info['sha256'] and (O/name).stat().st_size==info['size'];q['source_manifest']+=1
source=json.loads((O/'SOURCE_REGISTER.json').read_text());expected=[(dt.datetime(2022,1,1,0,30)+dt.timedelta(hours=h)).strftime('%Y%m%d:%H%M') for h in range(17520)];raw={}
for r in source:
 p=O/r['filename'];assert sha(p)==r['sha256'];j=json.loads(p.read_text(),parse_float=Decimal);assert j['meta']['outputs']['hourly']['variables']['P']['units']=='W';rr=j['outputs']['hourly'];assert [e['time'] for e in rr]==expected; a=defaultdict(int)
 for e in rr:
  v=Decimal(str(e['P']))*SCALE/1000;assert v.is_finite() and v>=0 and v==int(v);a[dt.datetime.strptime(e['time'][:8],'%Y%m%d').date().isoformat()]+=int(v);q['hourly']+=1
 raw[r['site'],r['array']]=a

def load(site):
 data=defaultdict(list)
 for row in csv.DictReader((O/f'{site}_daily_simulated_index.csv').open()):
  d=row['date'];vals=tuple(int(F(row[a])*SCALE) for a in 'ABCD')
  for a,v in zip('ABCD',vals):assert F(row[a])*SCALE==v==raw[site,a][d];q['daily']+=1
  data[d[:7]].append(vals)
 for m,x in data.items():assert len(x)==calendar.monthrange(*map(int,m.split('-')))[1]
 return data

def groups(a,u,c):
 mx=max(a);out=[];cn,cd=c.numerator,c.denominator
 for bits in range(1,16):
  inside=tuple(i for i in range(4) if bits>>i&1);outside=[a[i] for i in range(4) if not bits>>i&1];us=[u[i] for i in inside if u[i] is not None];maxu=max(us) if len(us)==len(inside) else None;minu=min(us) if us else None
  if maxu is not None and maxu<mx:continue
  if minu is not None and minu*cd<cn*mx:continue
  if outside:
   low=max(outside)
   if maxu is not None and cn*maxu<=cd*low:continue
   if minu is not None and minu<=low:continue
  out.append(inside)
 assert out
 return tuple(tuple(tuple(j for j in S if i!=j) for S in out) for i in range(4))

def cert(g,l,v,t):
 out=[];tn,td=t.numerator,t.denominator
 for i,peers in enumerate(g):
  below=True;notbelow=True;hold=False
  for Q in peers:
   sl=sum(l[j] for j in Q);n=len(Q)
   if n==0 or sl==0:hold=True;break
   if v[i] is None or td*n*v[i]>=tn*sl:below=False
   if any(v[j] is None for j in Q) or td*n*l[i]<tn*sum(v[j] for j in Q):notbelow=False
  assert not(below and notbelow) or hold
  out.append(3 if hold else 1 if below else 2 if notbelow else 0)
 return tuple(out)

def point(x,y,c,t):
 g=tuple(j for j in range(4) if x[j]*c.denominator>=c.numerator*max(x));out=[]
 for i in range(4):
  peer=[y[j] for j in g if j!=i];s=sum(peer)
  if not peer or not s:out.append((3,None));continue
  z=F(y[i]*len(peer),s);out.append((1 if z<t else 2,abs(z-t)))
 return tuple(out)

def update(row,truth,flags):
 for a,b in zip(truth,flags):
  row['opportunities']+=1;row['truth_defined']+=a in (1,2);row['truth_below']+=a==1;row[STATUS[b]]+=1
  if b in (1,2):row['issued']+=1;row['wrong']+=b!=a;row['correct_below']+=b==a==1

def totals(x):return tuple(sum(r[j] for r in x) for j in range(4))
def masked(x,xt,d):
 M=[]
 for i,s in product(range(4),(0,(len(x)-d)//2,len(x)-d)):
  hidden=tuple(sum(r[j] for r in x[s:s+d]) for j in range(4));a=tuple(xt[j]-hidden[j] if j==i else xt[j] for j in range(4));u=tuple(None if j==i else a[j] for j in range(4));mean=list(a);mean[i]=F(a[i]*len(x),len(x)-d);peer=list(a);den=sum(xt[j]-hidden[j] for j in range(4) if j!=i);assert den>0;peer[i]=a[i]+F(a[i]*sum(hidden[j] for j in range(4) if j!=i),den);M.append((a,u,{'mean':tuple(mean),'peer':tuple(peer),'zero':a}))
 return M

def write(name,rs):
 with (OUT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def summarize(rs,keys,fields):
 d={}
 for r in rs:
  k=tuple(r[f] for f in keys);d.setdefault(k,Counter()).update({f:int(r[f]) for f in fields})
 out=[]
 for k,a in d.items():
  z=dict(zip(keys,k));z.update(a)
  if 'issued' in a:z['coverage_pct']=100*a['issued']/a['opportunities'];z['below_recall_pct']=100*a['correct_below']/a['truth_below'] if a['truth_below'] else None
  out.append(z)
 return out

def run():
 rows=[];points=[];matches=[];directions=[]
 for site in SITES:
  data=load(site);ms=list(data)
  for c,t,d in GRID:
   for m,n in zip(ms,ms[1:]):
    x,y=data[m],data[n];xt,yt=totals(x),totals(y);truth=tuple(a for a,_ in point(xt,yt,c,t));gx=groups(xt,xt,c);assert cert(gx,yt,yt,t)==truth;xm=masked(x,xt,d);ym=masked(y,yt,d);gms=[groups(a,u,c) for a,u,_ in xm];counts=defaultdict(Counter);ps=defaultdict(list);seq=0
    for xi,(ax,ux,px) in enumerate(xm):
     g=gms[xi]
     for yi,(ly,vy,py) in enumerate(ym):
      q['masks']+=1;flags={'initial':cert(g,ly,vy,t),'reference_first':cert(gx,ly,vy,t),'evaluation_first':cert(g,yt,yt,t),'all_restored':truth}
      for k in range(4):
       for f in flags.values():assert f[k] not in (1,2) or f[k]==truth[k];q['cert_truth_checks']+=1
       a=flags['initial'][k];assert a not in (1,2) or a==flags['reference_first'][k]==flags['evaluation_first'][k];q['monotonic_checks']+=1
      for p,f in flags.items():update(counts[p],truth,f)
      # All target pairs at first gap starts in both periods, for every month and setting.
      if xi%3==yi%3==0:
       boxes={'initial':(ax,ux,ly,vy),'reference_first':(xt,xt,ly,vy),'evaluation_first':(ax,ux,yt,yt),'all_restored':(xt,xt,yt,yt)}
       for p,bx in boxes.items():assert tuple(e[0] for e in sweep(*bx,c,t))==flags[p];q['sweep_focus_parity']+=4
      for meth in ('mean','peer','zero'):
       for policy,xx,yy in [('initial',px[meth],py[meth]),('reference_first',xt,py[meth]),('evaluation_first',px[meth],yt)]:
        pts=point(xx,yy,c,t);fs=tuple(p[0] for p in pts);name=meth+'_'+policy;update(counts[name],truth,fs)
        for k,(f,margin) in enumerate(pts):
         if flags[policy][k] in (1,2):assert f==flags[policy][k];q['admissible_point_checks']+=1
         if f in (1,2):ps[name].append((margin,seq*4+k,f,truth[k]))
      seq+=1
    key=dict(site=site,reference_month=m,evaluation_month=n,c=str(c),t=str(t),gap_days=d)
    for p in POL:rows.append(dict(**key,policy=p,records=0 if p=='initial' else 2*d if p=='all_restored' else d,**{k:counts[p][k] for k in FIELDS}))
    for meth,pol in product(('mean','peer','zero'),POL[:3]):
     name=meth+'_'+pol; arr=ps[name];target=counts[pol]['issued'];arr.sort(key=lambda z:(-z[0],z[1]));sel=arr[:target];p=counts[name];records=0 if pol=='initial' else d
     points.append(dict(**key,policy=name,records=records,**{k:p[k] for k in FIELDS}));matches.append(dict(**key,method=name,certificate_policy=pol,records=records,opportunities=p['opportunities'],truth_defined=p['truth_defined'],truth_below=p['truth_below'],certificate_issued=target,certificate_correct_below=counts[pol]['correct_below'],point_available=len(arr),point_matched_issued=len(sel),shortfall=max(0,target-len(arr)),point_matched_wrong=sum(f!=a for _,_,f,a in sel),point_matched_correct_below=sum(f==a==1 for _,_,f,a in sel)))
    a,b=counts['reference_first'],counts['evaluation_first'];directions.append(dict(**key,truth_below=a['truth_below'],truth_defined=a['truth_defined'],total_difference=b['issued']-a['issued'],below_difference=b['correct_below']-a['correct_below']))
   print(site,c,t,d,'done',flush=True)
 write('MONTH_CERTIFICATES.csv',rows);write('MONTH_POINT_ALL.csv',points);write('MONTH_POINT_MATCHED.csv',matches);write('PAIR_DIRECTIONS.csv',directions)
 orig=list(csv.DictReader((O/'MONTH_PAIR_RESULTS.csv').open()));key=lambda r:(r['site'],r['reference_month'],r['evaluation_month'],r['policy']);a={key(r):r for r in rows+points if r['c']==r['t']=='19/20' and r['gap_days']==3}
 for r in orig:
  p={'all_six':'all_restored','mean_none':'mean_initial','zero_none':'zero_initial'}.get(r['policy'],r['policy']);k=(*key(r)[:3],p)
  for f in FIELDS:
   v=F(a[(*k[:3],'reference_first')][f]+a[(*k[:3],'evaluation_first')][f],2) if p=='random_expected' else a[k][f];assert F(r[f])==v,(k,f,r[f],v);q['baseline_fields']+=1
 ks=['site','c','t','gap_days','policy'];write('SITE_CERTIFICATES.csv',summarize(rows,ks,FIELDS));write('SITE_POINT_ALL.csv',summarize(points,ks,FIELDS));write('SITE_POINT_MATCHED.csv',summarize(matches,['site','c','t','gap_days','method','certificate_policy','records'],['opportunities','truth_defined','truth_below','certificate_issued','certificate_correct_below','point_available','point_matched_issued','shortfall','point_matched_wrong','point_matched_correct_below']))
 ss=[]
 for site in SITES:
  for c,t,d in GRID:
   k=(site,str(c),str(t),d);rs=[r for r in directions if tuple(r[f] for f in ['site','c','t','gap_days'])==k];assert len(rs)==23;z=dict(zip(['site','c','t','gap_days'],k));z['total_diff']=sum(r['total_difference'] for r in rs);z['below_diff']=sum(r['below_difference'] for r in rs);z['below_defined_pairs']=sum(r['truth_below']>0 for r in rs);z['truth_defined']=sum(r['truth_defined'] for r in rs);z['truth_below']=sum(r['truth_below'] for r in rs)
   for typ in ['total','below']:
    vs=[r[f'{typ}_difference'] for r in rs if typ=='total' or r['truth_below']>0];z[typ+'_wins']=sum(v>0 for v in vs);z[typ+'_ties']=sum(v==0 for v in vs);z[typ+'_losses']=sum(v<0 for v in vs)
   ss.append(z)
 write('SENSITIVITY_DIRECTIONS.csv',ss);(OUT/'QA.json').write_text(json.dumps(dict(status='PASS',counts=dict(q),design_cells=len(ss),month_certificate_rows=len(rows),month_point_rows=len(points),matched_point_rows=len(matches),baseline_rows=len(orig),scope='Same previously inspected simulated cohorts; not field validation.'),indent=2)+'\n');print(dict(q),flush=True)
if __name__=='__main__':run()
