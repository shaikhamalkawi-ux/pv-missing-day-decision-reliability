
import calendar, csv, hashlib, itertools, json, math, sys, time, datetime as dt
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
import pandas as pd
from dual import sweep, brute

SITES={'Al_Ain_UAE':(24.2075,55.7447),'Madrid_Spain':(40.4168,-3.7038)}
# Fixed before source acquisition; artificial comparison cohort, no actual plant claim.
ARRAYS={'A':(25,0,10),'B':(25,-10,12),'C':(30,0,14),'D':(20,10,12)}
YEARS=(2022,2023)
BASE='https://re.jrc.ec.europa.eu/api/v5_3/seriescalc'
POLICIES=['initial','reference_first','evaluation_first','random_expected','all_six']
POINTS=['mean_none','mean_reference_first','mean_evaluation_first','zero_none']
NAMES={0:'UNRESOLVED',1:'BELOW',2:'NOT BELOW',3:'HOLD'}
C=T=F(19,20)

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path, x): Path(path).write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf-8')
def expected_times(years=YEARS):
    return pd.date_range(f'{years[0]}-01-01 00:30',f'{years[-1]}-12-31 23:30',freq='h',tz='UTC')
def source_params(site,array):
    lat,lon=SITES[site];angle,aspect,loss=ARRAYS[array]
    return dict(lat=lat,lon=lon,startyear=YEARS[0],endyear=YEARS[-1],raddatabase='PVGIS-ERA5',pvcalculation=1,peakpower=1,pvtechchoice='crystSi',mountingplace='free',loss=loss,trackingtype=0,angle=angle,aspect=aspect,optimalinclination=0,optimalangles=0,usehorizon=1,components=0,outputformat='json')
def parse_pvgis(path,expected=None):
    expected=expected_times() if expected is None else expected
    obj=json.loads(Path(path).read_text(),parse_float=Decimal)
    assert 'ERA5' in json.dumps(obj['inputs'],default=str).upper(),'Unexpected database metadata'
    rows=obj['outputs']['hourly']; ts=pd.DatetimeIndex(pd.to_datetime([r['time'] for r in rows],format='%Y%m%d:%H%M',utc=True))
    assert ts.equals(expected), 'Missing, duplicate, shifted or out-of-order timestamps'
    units=obj.get('meta',{}).get('outputs',{}).get('hourly',{}).get('variables',{}).get('P',{}).get('units')
    if units is not None: assert str(units).strip().lower() in ('w','watt','watts'),f'Unexpected P units {units}'
    daily={}; n=Counter()
    for stamp,r in zip(ts,rows):
        q=Decimal(str(r['P']));assert q.is_finite() and q>=0,'Invalid P'
        d=stamp.strftime('%Y-%m-%d');daily[d]=daily.get(d,F(0))+F(q)/1000;n[d]+=1
    assert all(v==24 for v in n.values()),'Incomplete UTC days'
    return daily,{'hours':len(rows),'days':len(daily),'P_units':units or 'W per official hourly documentation','utc_first':str(ts[0]),'utc_last':str(ts[-1]),'inputs':obj['inputs'],'sha256':sha(path)}
def truth_flags(x,y):
    # Separate direct complete-record implementation; no interval solver in comparator.
    group=[j for j,v in enumerate(x) if v>=C*max(x)];out=[]
    for i in range(len(x)):
        peers=[y[j] for j in group if j!=i]
        out.append(3 if not peers or sum(peers)==0 else (1 if y[i]*len(peers)<T*sum(peers) else 2))
    return out
def starts(n):return sorted({0,(n-3)//2,n-3})
def month_vectors(daily):
    assert all(list(daily[a])==list(daily['A']) for a in ARRAYS),'Array date support mismatch'
    months={}
    for d in daily['A']:
        months.setdefault(d[:7],[]).append(tuple(daily[a][d] for a in ARRAYS))
    for m,rows in months.items():
        y,k=map(int,m.split('-'));assert len(rows)==calendar.monthrange(y,k)[1]
    return months

def evaluate(daily,site):
    months=month_vectors(daily);keys=list(months);counts={};parity=0;masks=0
    for m,n in zip(keys,keys[1:]):
        assert pd.Period(n,'M')==pd.Period(m,'M')+1,'Nonconsecutive month pair'
        x,y=months[m],months[n];J=len(ARRAYS)
        xt=[sum(r[j] for r in x) for j in range(J)];yt=[sum(r[j] for r in y) for j in range(J)];truth=truth_flags(xt,yt)
        assert [a[0] for a in sweep(xt,xt,yt,yt,C,T)]==truth
        for i,j,sx,sy in itertools.product(range(J),range(J),starts(len(x)),starts(len(y))):
            masks+=1
            ax=xt.copy();ly=yt.copy();ax[i]-=sum(r[i] for r in x[sx:sx+3]);ly[j]-=sum(r[j] for r in y[sy:sy+3]);ux=ax.copy();vy=ly.copy();ux[i]=None;vy[j]=None
            boxes={'initial':(ax,ux,ly,vy),'reference_first':(xt,xt,ly,vy),'evaluation_first':(ax,ux,yt,yt),'all_six':(xt,xt,yt,yt)}
            def record(name,flags,weight=F(1),cert=True):
                row=counts.setdefault((m,n,name),Counter())
                for k,status in enumerate(flags):
                    row['opportunities']+=weight;row['truth_below']+=weight*(truth[k]==1);row['truth_defined']+=weight*(truth[k] in (1,2));row[NAMES[status]]+=weight
                    if status in (1,2):
                        row['issued']+=weight;row['wrong']+=weight*(status!=truth[k]);row['correct_below']+=weight*(status==truth[k]==1)
                        if cert:assert status==truth[k],(site,m,n,name,k,status,truth[k])
            result={}
            for name,(a,u,l,v) in boxes.items():
                # Both independently implemented exact solvers are checked on every distinct box.
                b,_=brute(a,u,l,v,C,T); sw=sweep(a,u,l,v,C,T);assert b==sw,(site,m,n,name);parity+=J
                flags=[e[0] for e in sw];result[name]=flags;record(name,flags)
            for name in ['reference_first','evaluation_first']:
                record('random_expected',result[name],F(1,2))
            assert all(a not in (1,2) or a==b==c0 for a,b,c0 in zip(result['initial'],result['reference_first'],result['evaluation_first']))
            assert result['all_six']==truth
            # Point comparators use exactly the same information at each budget.
            mx=ax.copy();my=ly.copy();mx[i]*=F(len(x),len(x)-3);my[j]*=F(len(y),len(y)-3)
            for name,xx,yy in [('mean_none',mx,my),('mean_reference_first',xt,my),('mean_evaluation_first',mx,yt),('zero_none',ax,ly)]:record(name,truth_flags(xx,yy),cert=False)
    rows=[]
    for (m,n,p),v in counts.items():
        d=dict(site=site,reference_month=m,evaluation_month=n,policy=p,records=0 if p in ('initial','mean_none','zero_none') else 6 if p=='all_six' else 3)
        for col in ['opportunities','truth_defined','truth_below','issued','wrong','correct_below','BELOW','NOT BELOW','UNRESOLVED','HOLD']:d[col]=str(v[col])
        d['coverage_pct']=float(100*v['issued']/v['opportunities']);d['below_recall_pct']=float(100*v['correct_below']/v['truth_below']) if v['truth_below'] else None
        rows.append(d)
    return rows,{'masks':masks,'focus_solver_parity':parity,'month_pairs':len(keys)-1}
