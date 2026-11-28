"""R64 preregistered research-only engineering utility audit.
Select reference peers in a complete or masked month; evaluate identical fully recorded
NEXT calendar month values. Leave focus array out. A 95% or 90% relative-yield review
flag is illustrative, NOT a fault diagnosis. Complete prior-month shortlist defines the
comparison protocol, not physical truth. Never assume near-best peers superior.
No new data or tuning; source-local, previously inspected months.
"""
import argparse, itertools, json
from pathlib import Path
from collections import Counter
import numpy as np
C=.95
EPS=1e-9
METHODS=['common_retained','single_zero','single_mean','single_peer']
CUTS=(.95,.90)
def select(y):
    return y>=C*np.max(y,axis=-1,keepdims=True)-EPS

def nextmonth(m):
    y,n=map(int,m.split('-'))
    return f'{y+(n==12):04d}-{n%12+1:02d}'

def peer_ref(membership, y, method='mean', min_peers=1):
    # membership [masks,J]; return [masks,focus]; no self-reference.
    m=np.asarray(membership,bool);J=len(y)
    keep=m[:,None,:]&~np.eye(J,dtype=bool)[None,:,:]
    n=keep.sum(-1)
    if method=='mean':
        b=np.divide((keep*y[None,None,:]).sum(-1),n,out=np.full(n.shape,np.nan),where=n>=min_peers)
    else:
        vals=np.where(keep,y[None,None,:],np.inf);sv=np.sort(vals,axis=-1)
        left=np.maximum((n-1)//2,0);right=np.maximum(n//2,0)
        b=(np.take_along_axis(sv,left[...,None],-1)[...,0]+np.take_along_axis(sv,right[...,None],-1)[...,0])/2
    return np.where((n>=min_peers)&(b>0)&np.isfinite(b),b,np.nan),n

def observe(A,missing):
    n,J=A.shape
    u=np.where(missing,np.inf,A)
    mask=~np.eye(J,dtype=bool)[None,:,:]
    rival_u=np.max(np.where(mask,u[:,None,:],-np.inf),axis=-1)
    rival_l=np.max(np.where(mask,A[:,None,:],-np.inf),axis=-1)
    inc=A>=C*rival_u-EPS
    out=u<C*rival_l-EPS
    assert not np.any(inc&out)
    return inc,out

def bound_reference(inc,out,y,A,missing):
    """Outer bound over all subsets containing necessary members and excluding impossible
    members; ignores joint membership constraints, so deliberately conservative.
    If mandatory peers are absent, use the possible-peer range only when an empty group is impossible.
    """
    n,J=inc.shape
    eye=np.eye(J,dtype=bool)[None,:,:]
    must=inc[:,None,:]&~eye
    opt=(~inc&~out)[:,None,:]&~eye
    cnt=must.sum(-1);cntopt=opt.sum(-1)
    s=(must*y[None,None,:]).sum(-1)
    init=np.divide(s,cnt,out=np.full(s.shape,np.nan),where=cnt>0)
    lo=init.copy();hi=init.copy()
    order=np.argsort(y,kind='stable')
    for seq,low in [(order,True),(order[::-1],False)]:
        sumv=s.copy();ct=cnt.copy()
        for j in seq:
            b=opt[:,:,j]
            sumv+=b*y[j];ct+=b
            v=np.divide(sumv,ct,out=np.full(s.shape,np.nan),where=ct>0)
            if low: lo=np.minimum(lo,v)
            else: hi=np.maximum(hi,v)
    # New no-empty certificate: a finite focus cannot be the sole shortlist
    # member if a rival's measured lower endpoint reaches c times its upper.
    # Otherwise an empty leave-one-out reference remains possible.
    U=np.where(missing,np.inf,A)
    rlo=np.max(np.where(~eye,A[:,None,:],-np.inf),axis=-1)
    no_empty=(cnt>0)|(rlo>=C*U-EPS)
    # With no individually mandatory peer, the mean of a nonempty group
    # lies between the minimum and maximum possible peer value.
    possible=(~out)[:,None,:]&~eye
    minp=np.min(np.where(possible,y[None,None,:],np.inf),axis=-1)
    maxp=np.max(np.where(possible,y[None,None,:],-np.inf),axis=-1)
    lo=np.where(cnt>0,lo,minp);hi=np.where(cnt>0,hi,maxp)
    valid=no_empty&(lo>0)&np.isfinite(lo)&np.isfinite(hi)&(hi>=lo)
    return np.where(valid,lo,np.nan),np.where(valid,hi,np.nan)

def compare(m,ref,y,method='mean',min_peers=1):
    b,n=peer_ref(m,y,method,min_peers)
    b0,n0=peer_ref(ref,y,method,min_peers)
    b0=np.broadcast_to(b0,b.shape)
    a=np.isfinite(b);r=np.isfinite(b0);both=a&r
    idx=np.divide(y[None,:],b,out=np.full(b.shape,np.nan),where=a)*100
    idx0=np.divide(y[None,:],b0,out=np.full(b0.shape,np.nan),where=r)*100
    d=np.abs(idx-idx0)
    ret=Counter({'focus_possible':int(b.size),'both_available':int(both.sum()),
        'full_reference_unavailable':int((~r).sum()),'method_reference_unavailable':int((~a).sum()),
        'lost_reference':int((r&~a).sum()),'gained_reference':int((~r&a).sum()),
        'changed_index_gt_0p1pp':int((both&(d>.1)).sum()),'changed_index_gt_1pp':int((both&(d>1)).sum()),
        'changed_index_gt_5pp':int((both&(d>5)).sum()),'absolute_index_difference_sum_pp':float(d[both].sum()),
        'maximum_index_difference_pp':float(d[both].max()) if both.any() else 0,
        'changed_list':int(np.any(m!=ref,axis=1).sum()),'masks':int(len(m))})
    for q in CUTS:
        tag=str(int(q*100))
        f=y[None,:]<q*b
        f0=y[None,:]<q*b0
        ret['flag'+tag+'_changed'] = int((both&(f!=f0)).sum())
        ret['flag'+tag+'_extra'] = int((both&f&~f0).sum())
        ret['flag'+tag+'_missed'] = int((both&~f&f0).sum())
    return ret,d[both]

def add(a,b):
    for k,v in b.items():
        if k.startswith('maximum_'):a[k]=max(a[k],v)
        else:a[k]+=v

def bounds_test(inc,out,truth,y,A,missing):
    lo,hi=bound_reference(inc,out,y,A,missing)
    b0,_=peer_ref(truth,y)
    b0=np.broadcast_to(b0,lo.shape)
    valid=np.isfinite(lo)&np.isfinite(hi)
    assert np.all(~valid|(np.isfinite(b0)&(b0>=lo-1e-7)&(b0<=hi+1e-7)))
    ret=Counter({'focus_possible':int(lo.size),'reference_bound_available':int(valid.sum()),'full_reference_available':int(np.isfinite(b0).sum())})
    for q in CUTS:
        tag=str(int(q*100))
        below=valid&(y[None,:]<q*lo)
        above=valid&(y[None,:]>=q*hi)
        ref=y[None,:]<q*b0
        wrong=(below&~ref)|(above&ref)
        assert not wrong.any()
        ret['flag'+tag+'_resolved']=int((below|above).sum())
        ret['flag'+tag+'_below']=int(below.sum())
        ret['flag'+tag+'_wrong']=int(wrong.sum())
    return ret

def evaluate(test,ids,site):
    J=len(ids);assert J>=3
    D={str(m):np.asarray(v,float) for m,v in test}
    pairs=[(m,nextmonth(m)) for m in D if nextmonth(m) in D]
    report={'site':site,'state':'R64B_NO_EMPTY_CERTIFICATE_RESEARCH_ONLY','pairs':pairs,'ids':ids,'monthly':[],'summary':{}}
    agg={k:Counter() for k in METHODS}
    aggmedian={k:Counter() for k in METHODS}
    aggmin2={k:Counter() for k in METHODS}
    bnd={k:Counter() for k in ['single_initial','two_initial','two_day_major_3','two_low_retained_3','three_initial','three_day_major_3','three_low_retained_3']}
    allpeer=Counter();allpeer_rows=[]
    ds={k:[] for k in METHODS}
    examples=[]
    for m,nm in pairs:
        v=D[m];yn=D[nm].sum(0);Y=v.sum(0)
        assert (v>=0).all() and np.isfinite(v).all() and np.isfinite(yn).all() and Y.max()>0 and yn.max()>0
        truth=select(Y[None,:])
        trb,trn=peer_ref(truth,yn)
        ab,an=peer_ref(np.ones_like(truth),yn)
        ok=np.isfinite(trb)&np.isfinite(ab)
        # Is a reference selected from previous near-best actually higher than ALL peers next month?
        rr=np.divide(trb,ab,out=np.full(trb.shape,np.nan),where=ok)
        ap=Counter({'focus_possible':J,'both_available':int(ok.sum()),'near_best_unavailable':int((~np.isfinite(trb)).sum()),
            'near_best_higher':int((ok&(rr>1+1e-9)).sum()),'near_best_lower':int((ok&(rr<1-1e-9)).sum()),
            'near_best_equal':int((ok&(np.abs(rr-1)<=1e-9)).sum()),'reference_ratio_sum':float(rr[ok].sum()),
            'near_best_members':int(truth.sum()),'next_month_members':int(select(yn[None,:]).sum()),
            'prior_members_still_near_best':int((truth&select(yn[None,:])).sum()),'pairs':1})
        for q in CUTS:
            ap[f'flag{int(q*100)}_diff_from_all_peers']=int((ok&((yn[None,:]<q*trb)!=(yn[None,:]<q*ab))).sum())
        allpeer.update(ap)
        allpeer_rows.append({'month':m,'next_month':nm,**dict(ap)})
        cur={k:Counter() for k in METHODS};cb={k:Counter() for k in bnd}
        for s in range(len(v)-2):
            hidden=v[s:s+3];ret=np.concatenate([v[:s],v[s+3:]],axis=0)
            R=ret.sum(0)
            # One common gap vs one target gap, not pooled.
            point={'common_retained':select(R[None,:])}
            A=np.broadcast_to(Y,(J,J)).copy();A[np.arange(J),np.arange(J)]=R
            point['single_zero']=select(A)
            M=A.copy();M[np.arange(J),np.arange(J)]=R*len(v)/(len(v)-3)
            point['single_mean']=select(M)
            P=A.copy();available=np.ones(J,bool)
            for j in range(J):
                peers=np.mean(v[:,np.arange(J)!=j],axis=1)
                a=v[s-1,j]/peers[s-1] if s>0 and peers[s-1]>0 else None
                b=v[s+3,j]/peers[s+3] if s+3<len(v) and peers[s+3]>0 else None
                if a is None and b is None: available[j]=False;continue
                r=np.array([b if a is None else a if b is None else a*(1-k/4)+b*k/4 for k in (1,2,3)])
                P[j,j]=R[j]+np.dot(peers[s:s+3],r)
            point['single_peer']=select(P[available])
            for k,mm in point.items():
                if len(mm)==0:continue
                res,d=compare(mm,truth,yn)
                add(agg[k],res);add(cur[k],res);ds[k].append(d)
                add(aggmedian[k],compare(mm,truth,yn,'median')[0])
                add(aggmin2[k],compare(mm,truth,yn,'mean',2)[0])
                # Capture reproducible locator for largest index shift, not raw source values.
                if len(d) and res['maximum_index_difference_pp']>0:
                    examples.append({'method':k,'month':m,'next_month':nm,'start_day':s+1,'max_difference_pp':res['maximum_index_difference_pp']})
            # Conservative downstream decision envelope. Only valid measured totals used.
            mask=np.eye(J,dtype=bool)
            i,o=observe(A,mask);res=bounds_test(i,o,truth,yn,A,mask);cb['single_initial'].update(res);bnd['single_initial'].update(res)
            for k,name in [(2,'two'),(3,'three')]:
                if k>=J:continue
                js=np.array(list(itertools.combinations(range(J),k)))
                N=len(js);rr=np.arange(N)
                mask=np.zeros((N,J),bool);mask[rr[:,None],js]=True
                L=np.where(mask,R,Y)
                i,o=observe(L,mask);res=bounds_test(i,o,truth,yn,L,mask);cb[name+'_initial'].update(res);bnd[name+'_initial'].update(res)
                # Compare identical budgets (3 exact daily retrievals). Daily-major uses
                # day 1 for 2 or 3 targets; for 2 it uses day 2 of first target.
                for pol in ['day_major','low_retained']:
                    low=L.copy();rem=mask.astype(int)*3
                    if pol=='low_retained':
                        first=js[rr,np.argmin(np.take_along_axis(L,js,1),1)]
                        order=[(first,d) for d in range(3)]
                    else:order=[(js[:,b%k],b//k) for b in range(3)]
                    for j,d in order:
                        low[rr,j]+=hidden[d,j];rem[rr,j]-=1
                    i,o=observe(low,rem>0);res=bounds_test(i,o,truth,yn,low,rem>0)
                    tag=name+'_'+pol+'_3';cb[tag].update(res);bnd[tag].update(res)
        report['monthly'].append({'month':m,'next_month':nm,'methods':{k:dict(x) for k,x in cur.items()},'conditional_flags':{k:dict(x) for k,x in cb.items()}})
    for k,x in agg.items():
        d=np.concatenate(ds[k]) if ds[k] else np.array([])
        report['summary'][k]={**dict(x),'index_diff_quantiles_pp':np.quantile(d,[.5,.9,.95,.99,1]).tolist() if len(d) else []}
    report['median_reference_sensitivity']={k:dict(x) for k,x in aggmedian.items()}
    report['two_peer_minimum_sensitivity']={k:dict(x) for k,x in aggmin2.items()}
    report['all_peer_comparison']=dict(allpeer);report['all_peer_monthly']=allpeer_rows
    report['conditional_flags']={k:dict(x) for k,x in bnd.items()}
    report['examples']={k:sorted((r for r in examples if r['method']==k),key=lambda x:-x['max_difference_pp'])[:3] for k in METHODS}
    report['limits']=['Next month fully observed only; no field fault labels or causal effects. Same subsequent values across all comparisons; prior complete shortlist is protocol reference, not ground truth health.',
       'Only consecutive complete previously inspected test months. No across-source pooling; NIST small pilot.',
       'No self-reference; require positive peer denominator, hold empty group. Primary mean; median and minimum two peers sensitivity.',
       'Flag thresholds 95% and 90% illustrative, not maintenance prescriptions. No imputation used in conditional review.',
       'Conditional outer reference bounds ignore joint feasible shortlist constraints; only certified below/not below if a peer is guaranteed to exist and the lower denominator bound is positive. All-zero source held.']
    print('R64B_RESULT',site,json.dumps({k:report[k] for k in ['pairs','summary','all_peer_comparison','conditional_flags','examples']}),flush=True)
    return report

if __name__=='__main__':
    import r55_pmedc_paired_bounds_original_source as src
    a=argparse.ArgumentParser();a.add_argument('--source',required=True);a.add_argument('--out',required=True);args=a.parse_args()
    m=src.read_months(args.source)
    assert len(m)==79 and src.BLOB=='5611277efdd581bb839ec380239846a43ebe0ba7'
    res=evaluate([(r['month'],r['days']) for r in m[55:]],[str(i) for i in range(1,15)],'MORE-EU')
    Path(args.out).mkdir(parents=True,exist_ok=True)
    Path(args.out,'more_eu_r64b.json').write_text(json.dumps(res,indent=2)+'\n')
