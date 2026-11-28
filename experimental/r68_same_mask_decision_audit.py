"""R68 bounded matched-mask audit requested by reviewer.
Same MORE-EU reference/next-month pairs; no new thresholds, predictor or source.
Exact source-decimal summation checks the floating implementation on every single-target
three-day mask at each calendar recovery prefix (0..3). Selection of worked example:
first chronological peer-point disagreement where exact certificate initially abstains.
"""
import csv, calendar, json, hashlib, math, argparse
from decimal import Decimal, localcontext
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import r55_pmedc_paired_bounds_original_source as src
import r64b_nonempty_reference_certificate as base
import r65_exact_reference_envelope as r65

def raw_exact(path):
    days={}
    with localcontext() as ctx:
        ctx.prec=100
        with open(path,encoding='utf-8-sig',newline='') as f:
            rd=csv.reader(f);head=next(rd);assert len(head)==15
            for row in rd:
                date,clock=row[0].split();d,m,y=map(int,date.split('/'));day=f'{y+2000:04d}-{m:02d}-{d:02d}'
                vals=days.setdefault(day,[Decimal(0)]*14)
                for j,x in enumerate(row[1:]):vals[j]+=Decimal(x)
    return days

def maxfrac(a,b):
    return a if a[0]*b[1]>=b[0]*a[1] else b
def minfrac(a,b):
    return a if a[0]*b[1]<=b[0]*a[1] else b

def exact(A,j,Y,closed):
    # Complete known prefix, optional one unbounded target. Exact decimal integer sums.
    J=len(A);allids=list(range(J));a=max(A)
    known=sorted([i for i in allids if closed or i!=j],key=lambda i:-A[i])
    lo=[None]*J;hi=[None]*J;bad=[False]*J;fam=[]
    for n in range(len(known)+1):
        for ext in ([False] if closed else [False,True]):
            T=known[:n]+([j] if ext else [])
            if not T:continue
            K=[i for i in T if closed or i!=j]
            # v_T=min(max U, min U/c), with c=19/20.
            cap=None if not K else (20*min(A[i] for i in K),19)
            if not ext:
                cap=minfrac(cap,(max(A[i] for i in K),1))
            b=max((A[i] for i in allids if i not in T),default=-1)
            if cap is not None and (cap[0]<a*cap[1] or 19*cap[0]<=20*b*cap[1]):continue
            fam.append(sorted(T))
            total=sum(Y[i] for i in T)
            for i in allids:
                p=len(T)-int(i in T);s=total-(Y[i] if i in T else 0)
                if p==0 or s==0:bad[i]=True;continue
                f=(s,p);lo[i]=f if lo[i] is None else minfrac(lo[i],f);hi[i]=f if hi[i] is None else maxfrac(hi[i],f)
    assert fam
    st=np.array([3 if bad[i] else 1 if 20*Y[i]*lo[i][1]<19*lo[i][0] else 2 if 20*Y[i]*hi[i][1]>=19*hi[i][0] else 0 for i in allids],int)
    return st,lo,hi,fam

def float_status(A,missing,y):
    lo,hi=r65.exact_bounds(A,np.where(missing,np.inf,A),y)
    ok=np.isfinite(lo)&np.isfinite(hi)
    return np.where(ok,np.where(y[None,:]<.95*lo,1,np.where(y[None,:]>=.95*hi,2,0)),3)

def point_flags(P,y):
    b,_=base.peer_ref(base.select(P),y);return np.where(np.isfinite(b),np.where(y[None,:]<.95*b,1,2),3)

def resolved(s):return (s==1)|(s==2)
def count(x,truth):
    r=resolved(x);t=resolved(truth)
    return {'possible':int(x.size),'issued':int(r.sum()),'wrong_defined':int((r&t&(x!=truth)).sum()),'issued_without_defined_reference':int((r&~t).sum()),'not_issued':int((~r).sum()),'below':int((x==1).sum()),'not_below':int((x==2).sum()),'unresolved':int((x==0).sum()),'hold':int((x==3).sum())}

def run(path,out):
    M=src.read_months(path);D={r['month']:np.array(r['days']) for r in M[55:]}
    days=raw_exact(path);pairs=[(m,base.nextmonth(m)) for m in D if base.nextmonth(m) in D]
    assert len(pairs)==18
    # integer scale is derived from the actual exact sums, not imposed rounding.
    with localcontext() as ctx:
        ctx.prec=100
        used=[x for day,row in days.items() if day[:7] in D for x in row]
        dp=max(0,max(-x.as_tuple().exponent for x in used));scale=10**dp
        X={m:[[int(x*scale) for x in days[day]] for day in sorted(days) if day[:7]==m] for m in D}
        assert all(len(X[m])==len(v) for m,v in D.items())
    J=14;rows=np.arange(J);mask=np.eye(J,dtype=bool);policies=['zero','mean','peer','certificate_0','certificate_1','certificate_2','certificate_3']
    totals={k:Counter() for k in policies};cross=Counter();parity=Counter();monthly=[];example=None;starts=0
    for m,nm in pairs:
        v=D[m];y=D[nm].sum(0);Y=v.sum(0);x=X[m];xx=X[nm]
        aY=[sum(r[j] for r in x) for j in rows];ay=[sum(r[j] for r in xx) for j in rows]
        tr=exact(aY,0,ay,True)[0];truth=np.broadcast_to(tr,(J,J))
        assert np.array_equal(tr,point_flags(Y[None,:],y)[0])
        assert resolved(tr).all()
        mt={k:Counter() for k in policies}
        for s in range(len(v)-2):
            starts+=1;ret=np.concatenate([v[:s],v[s+3:]],axis=0);R=ret.sum(0)
            A=np.broadcast_to(Y,(J,J)).copy();A[rows,rows]=R
            P=A.copy();M1=A.copy();M1[rows,rows]=R*len(v)/(len(v)-3)
            for j in rows:
                peers=np.mean(v[:,rows!=j],axis=1)
                a=v[s-1,j]/peers[s-1] if s>0 and peers[s-1]>0 else None
                b=v[s+3,j]/peers[s+3] if s+3<len(v) and peers[s+3]>0 else None
                assert a is not None or b is not None
                r=np.array([b if a is None else a if b is None else a*(1-k/4)+b*k/4 for k in (1,2,3)])
                P[j,j]=R[j]+np.dot(peers[s:s+3],r)
            obs={'zero':point_flags(A,y),'mean':point_flags(M1,y),'peer':point_flags(P,y)}
            values=[]
            for k in range(4):
                AA=A.copy()
                if k==3:AA[rows,rows]=Y
                elif k:AA[rows,rows]+=v[s:s+k].sum(0)
                fl=float_status(AA,mask if k<3 else np.zeros_like(mask),y)
                cert=[];details=[]
                for j in rows:
                    Ax=aY.copy();Ax[j]=sum(r[j] for d,r in enumerate(x) if not(s+k<=d<s+3))
                    ss,lo,hi,fam=exact(Ax,j,ay,k==3);cert.append(ss);details.append((Ax,lo,hi,fam))
                cert=np.array(cert);values.append(details);obs['certificate_'+str(k)]=cert
                parity['focus_checks']+=int(cert.size);parity['status_disagreements']+=int((cert!=fl).sum())
                assert np.all(~resolved(cert)|(cert==truth))
                if k:assert np.all(~resolved(obs['certificate_'+str(k-1)])|(cert==obs['certificate_'+str(k-1)]))
            initial=obs['certificate_0'];peer=obs['peer'];wrong=resolved(peer)&(peer!=truth)
            cross['peer_wrong_initial_fixed']+=int((wrong&resolved(initial)).sum())
            cross['peer_wrong_initial_abstain']+=int((wrong&~resolved(initial)).sum())
            cross['peer_undefined_initial_fixed']+=int((~resolved(peer)&resolved(initial)).sum())
            for k in policies:mt[k].update(count(obs[k],truth))
            if example is None and np.any(wrong&~resolved(initial)):
                j,i=map(int,np.argwhere(wrong&~resolved(initial))[0])
                def dec(n):return format(Decimal(n)/Decimal(scale),'f')
                def idx(z):return [str(u+1) for u in z]
                trace=[]
                for k in range(4):
                    Ax,lo,hi,fam=values[k][j];state=int(obs['certificate_'+str(k)][j,i])
                    # index bounds expressed as exact rational numbers (dimensionless percent)
                    L=None if state==3 else 100*ay[i]*hi[i][1]/hi[i][0]
                    H=None if state==3 else 100*ay[i]*lo[i][1]/lo[i][0]
                    trace.append({'recovered_records':k,'target_lower':dec(Ax[j]),'target_upper':dec(Ax[j]) if k==3 else None,'status':state,'index_lower_pct':L,'index_upper_pct':H,'feasible_groups':[idx(z) for z in fam]})
                example={'reference_month':m,'evaluation_month':nm,'gap_start_day':s+1,'masked_array':str(j+1),'focus_array':str(i+1),'prior_full_totals':[dec(z) for z in aY],'next_totals':[dec(z) for z in ay],'hidden_daily_sums':[dec(x[d][j]) for d in range(s,s+3)],'peer_estimated_target_total':float(P[j,j]),'peer_point_status':int(peer[j,i]),'truth_status':int(tr[i]),'full_reference_group':idx(exact(aY,0,ay,True)[3][0]),'trace':trace,'selection':'first chronological peer-point disagreement with initially unissued exact certificate; target and focus ascending; illustrative failure, not representative'}
        for k in policies:totals[k].update(mt[k])
        monthly.append({'month':m,'next_month':nm,'policy':{k:dict(z) for k,z in mt.items()}})
    assert starts==515
    assert totals['peer']['issued']==100939 and totals['peer']['wrong_defined']==35
    assert totals['certificate_0']['issued']==85780 and totals['certificate_3']['issued']==100940
    assert totals['mean']['wrong_defined']==465 and totals['zero']['wrong_defined']==141
    assert cross['peer_wrong_initial_fixed']==0 and cross['peer_wrong_initial_abstain']==35
    assert example is not None
    o={'source_git_blob':src.BLOB,'scope':'same 18 pairs, single-target common 3-day mask, 95%/95%, no new site; decimal exact daily and monthly sums from original CSV; floating point point-estimates retained','decimal_scale':dp,'pairs':pairs,'status_codes':{'0':'UNRESOLVED','1':'BELOW','2':'NOT BELOW','3':'HOLD'},'policy':{k:dict(z) for k,z in totals.items()},'cross':dict(cross),'parity':dict(parity),'example':example,'monthly':monthly}
    Path(out).mkdir(exist_ok=True,parents=True);Path(out,'r68_same_mask.json').write_text(json.dumps(o,indent=2)+'\n')
    print('R68_RESULT',json.dumps({k:o[k] for k in ['policy','cross','parity','example','decimal_scale']}),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.out)
