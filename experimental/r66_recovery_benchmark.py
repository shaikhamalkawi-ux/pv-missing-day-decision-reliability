"""R66 prespecified matched-budget benchmark.
All adjacent test-month pairs; primary c=t=.95, d=3, two or three incomplete targets.
Alternative c=.90,.975 and d=1,7 on two targets only; compare equal d-record budgets.
Oracle per-focus exact minimum on first, middle, last gap starts of each month only.
Use sorted hidden records solely in offline benchmark. No physical labels or recovery costs.
"""
import argparse,itertools,json,math
from pathlib import Path
import numpy as np
import r65_exact_reference_envelope as r65
from r64b_nonempty_reference_certificate import nextmonth
EPS=1e-9
CUTS=(.95,.90)
POL=['day','low','high','id','random_close','zero_lookahead','oracle_close']
def states(A,missing,y,c):
    r65.C=c
    lo,hi=r65.exact_bounds(A,np.where(missing,np.inf,A),y)
    valid=np.isfinite(lo)&np.isfinite(hi)
    st=np.stack([np.where(valid,np.where(y[None,:]<t*lo,1,np.where(y[None,:]>=t*hi,2,0)),3) for t in CUTS],axis=1)
    # 0 undecided; 1 below; 2 not below; 3 invalid/possibly empty/zero
    return st
def resolved(s):return (s==1)|(s==2)
def summarize(s):
    return np.stack([(s==i).sum(axis=(0,2)) for i in [1,2,0,3]],axis=1).astype(float)
def paircheck(st,truth,initial=None):
    res=resolved(st)
    assert np.all(~res|(st==truth))
    if initial is not None:assert np.all(~resolved(initial)|(st==initial))
def oracle(A,mask,js,hidden,Y,y,c,initial,truth):
    N,J=A.shape;k=js.shape[1];d=hidden.shape[0];rows=np.arange(N)
    sortedh=np.sort(hidden[:,js],axis=0)[::-1,:,:]
    pref=np.concatenate([np.zeros((1,N,k)),np.cumsum(sortedh,axis=0)],axis=0)
    cost=np.full(initial.shape,-1,dtype=np.int16);cost[resolved(initial)]=0
    # Largest r hidden values dominate every r-element partial subset by raising
    # lower totals; when r=d exact closure occurs. Enumerate all allocation vectors.
    for counts in sorted(itertools.product(range(d+1),repeat=k),key=sum):
        b=sum(counts)
        if b==0:continue
        need=np.any((cost<0)&resolved(truth),axis=(1,2))
        if not need.any():break
        take=np.flatnonzero(need);a=A[take].copy();missing=mask[take].copy()
        for p,r in enumerate(counts):
            j=js[take,p]
            a[np.arange(len(take)),j]=Y[j] if r==d else A[take,j]+pref[r,take,p]
            missing[np.arange(len(take)),j]=r<d
        st=states(a,missing,y,c);paircheck(st,truth[take],initial[take])
        z=cost[take];z[(z<0)&resolved(st)]=b;cost[take]=z
    assert np.array_equal(cost>=0,resolved(truth))
    hist=np.stack([np.bincount(cost[:,t,:].ravel()+1,minlength=d*k+2) for t in range(len(CUTS))],axis=0)
    return cost,hist
def evaluate(test,ids,site):
    D={str(m):np.asarray(v,float) for m,v in test};pairs=[(m,nextmonth(m)) for m in D if nextmonth(m) in D];J=len(ids)
    settings=[(.95,3,2),(.95,3,3),(.90,3,2),(.975,3,2),(.95,1,2),(.95,7,2)]
    result={'site':site,'pairs':pairs,'ids':ids,'thresholds':list(CUTS),'status_columns':['below','not_below','unresolved','hold'],'experiments':[]}
    for c,d,k in settings:
        if k>=J:continue
        js=np.array(list(itertools.combinations(range(J),k)),int);N=len(js);rows=np.arange(N)
        mask=np.zeros((N,J),bool);mask[rows[:,None],js]=True
        totals={p:np.zeros((2,4)) for p in ['initial']+POL}
        cross=np.zeros((2,4,4),int);monthly=[];n=0
        hist=np.zeros((2,d*k+2),int);or_n=0;or_policies={p:np.zeros((2,4)) for p in POL};or_opt=np.zeros((2,3),int)
        for m,nm in pairs:
            v=D[m];Y=v.sum(0);y=D[nm].sum(0)
            assert np.all(v>=0) and np.isfinite(v).all() and np.isfinite(y).all() and np.all(y>=0)
            assert Y.max()>0 and y.max()>0
            truth=np.broadcast_to(states(Y[None,:],np.zeros((1,J),bool),y,c),(N,2,J))
            mt={p:np.zeros((2,4)) for p in totals};mn=0
            chosen={0,(len(v)-d)//2,len(v)-d}
            for s in range(len(v)-d+1):
                hidden=v[s:s+d];R=np.concatenate([v[:s],v[s+d:]],axis=0).sum(0)
                A=np.where(mask,R,Y);init=states(A,mask,y,c);paircheck(init,truth)
                # Complete each candidate individually; exact same record budget d.
                closes=[];zeros=[]
                for p in range(k):
                    a=A.copy();miss=mask.copy();j=js[:,p];a[rows,j]=Y[j];miss[rows,j]=False
                    z=states(a,miss,y,c);paircheck(z,truth,init);closes.append(z)
                    # Observable zero-completion scenario only; scores possible resolution,
                    # not a guarantee or a claim that unobserved energy is zero.
                    az=A.copy();zz=states(az,miss,y,c);zeros.append(resolved(zz).sum(axis=2))
                cl=np.stack(closes,axis=1);zs=np.stack(zeros,axis=1)
                rvals=np.take_along_axis(A,js,axis=1)
                low=rvals.argmin(1);high=rvals.argmax(1)
                day_A=A.copy();rem=mask.astype(int)*d
                for b in range(d):
                    j=js[:,b%k];day_A[rows,j]+=hidden[b//k,j];rem[rows,j]-=1
                day_A=np.where(rem==0,np.where(mask,Y,day_A),day_A)
                day=states(day_A,rem>0,y,c);paircheck(day,truth,init)
                obs={'day':day,'low':cl[rows,low],'high':cl[rows,high],'id':cl[:,0]}
                # Separate observable/oracle order for each decision threshold;
                # maximize number of resolved labels in the same mask. Stable tie.
                for name,score in [('zero_lookahead',zs),('oracle_close',resolved(cl).sum(axis=3))]:
                    ix=score.argmax(1);obs[name]=np.stack([cl[rows,ix[:,t],t,:] for t in range(2)],axis=1)
                sums={p:summarize(st) for p,st in obs.items()}
                sums['random_close']=sum(summarize(z) for z in closes)/k
                sums['initial']=summarize(init)
                for p,z in sums.items():mt[p]+=z
                # Matched transition table (initial day order to low order) by status.
                for t in range(2):
                    cross[t]+=np.bincount((4*day[:,t,:]+obs['low'][:,t,:]).ravel(),minlength=16).reshape(4,4)
                # Exact minimum to each specific flag on deterministic stratified gap starts.
                if c==.95 and d==3 and s in chosen:
                    costs,h=oracle(A,mask,js,hidden,Y,y,c,init,truth)
                    hist+=h;or_n+=N*J
                    for p in POL:or_policies[p]+=sums[p]
                    for t in range(2):
                        cc=costs[:,t,:];or_opt[t]+=[int(((cc>=0)&(cc<=d)).sum()),int(((cc>0)&(cc<d)).sum()),int((cc>d).sum())]
                mn+=N*J
            for p in totals:totals[p]+=mt[p]
            n+=mn;monthly.append({'month':m,'next_month':nm,'opportunities':mn,'policy':{p:z.tolist() for p,z in mt.items()}})
        for p,z in totals.items():assert np.allclose(z.sum(1),n)
        o={'c':c,'days':d,'targets':k,'budget':d,'opportunities':n,'policy':{p:z.tolist() for p,z in totals.items()},'day_to_low_status_transition':cross.tolist(),'monthly':monthly,
           'oracle_sample':{'starts':'first, middle, last, deduplicated, all target combinations; c=.95 d=3 only','opportunities':or_n,'histogram_cost_minus1_to_full':hist.tolist(),'policies':{p:z.tolist() for p,z in or_policies.items()},'summary_columns':['within_budget','positive_minimum_less_than_budget','requires_more_than_budget'],'summary':or_opt.tolist()}}
        if c==.95 and d==3:
            for t in range(2):assert hist[t].sum()==or_n
        result['experiments'].append(o)
        print('R66_RESULT',site,json.dumps({k:o[k] for k in ['c','days','targets','opportunities','policy','day_to_low_status_transition','oracle_sample']}),flush=True)
    return result
if __name__=='__main__':
    import r55_pmedc_paired_bounds_original_source as src
    a=argparse.ArgumentParser();a.add_argument('--source',required=True);a.add_argument('--out',required=True);args=a.parse_args()
    m=src.read_months(args.source);assert len(m)==79 and src.BLOB=='5611277efdd581bb839ec380239846a43ebe0ba7'
    r=evaluate([(x['month'],x['days']) for x in m[55:]],[str(i) for i in range(1,15)],'MORE-EU')
    Path(args.out).mkdir(parents=True,exist_ok=True);Path(args.out,'more_eu_r66.json').write_text(json.dumps(r,indent=2)+'\n')
