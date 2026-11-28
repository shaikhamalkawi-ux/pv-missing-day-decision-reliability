"""Exact feasible shortlist envelopes, independent rectangular totals.
R65 research-only, same R64B source cohorts and downstream endpoint.
No additional data, upper cap, or new threshold. Enumerate measured prefixes and
subsets of unknown candidates; only up to three unknowns in source replays.
"""
import numpy as np
import itertools, json, argparse
from pathlib import Path
import r64b_nonempty_reference_certificate as base
C=base.C; EPS=base.EPS

def exact_bounds(A,U,y):
    """For U finite or infinite, any nonempty S is feasible iff
    u=min(max_{j in S} U_j, min_{j in S}(U_j+EPS)/C) >= max A,
    and C*u-EPS > max_{j notin S} A_j.  The EPS=1e-9 is inherited.
    Prefix acceleration requires U=A on known rows and U=infinity otherwise.
    Return exact extrema of all positive-denominator references, holding
    if ANY feasible reference is empty or has zero mean.
    """
    N,J=A.shape
    miss=np.isinf(U);k=int(miss.sum(1).max())
    assert np.all(miss|(U==A))
    lo=np.full((N,J),np.inf); hi=np.full((N,J),-np.inf)
    bad=np.zeros((N,J),bool); found=np.zeros(N,int)
    rows=np.arange(N)
    ma=A.max(1)
    # Sort known totals descending; missing candidates placed at end.
    order=np.argsort(np.where(miss,np.inf,-A),axis=1,kind='stable')
    rank=np.argsort(order,axis=1,kind='stable')
    # Missing subset masks (variable count across rows, always at most k).
    mr=np.cumsum(miss,axis=1)-1
    mm=[miss&((bits>>np.maximum(mr,0))&1>0) for bits in range(1<<k)]
    # A fixed candidate is included iff its total exceeds the common threshold;
    # therefore it is a descending prefix. Formula below rejects split ties
    # and impossible prefixes. Duplicate subsets do not affect extrema.
    for p in range(J+1):
        known=(rank<p)&~miss
        if p and p>int((~miss).sum(1).max()):break
        for unknown in mm:
            S=known|unknown
            nonempty=S.any(1)
            cap=np.minimum(np.max(np.where(S,U,-np.inf),axis=1),np.min(np.where(S,(U+EPS)/C,np.inf),axis=1))
            excluded=np.max(np.where(~S,A,-np.inf),axis=1)
            ok=nonempty&(cap>=ma)&(C*cap-EPS>excluded)
            if not ok.any():continue
            ix=rows[ok];m=S[ok];found[ix]+=1
            n=m.sum(1)[:,None]-m
            sums=(m*y).sum(1)[:,None]-m*y
            # Avoid subtractive zero artifacts: exact zero iff every selected peer has y=0.
            positive=(m&(y>0)).sum(1)[:,None]-(m&(y>0))
            valid=(n>0)&(positive>0)
            b=np.divide(sums,n,out=np.full(n.shape,np.nan),where=valid)
            bad[ix]|=~valid
            lo[ix]=np.minimum(lo[ix],np.where(valid,b,np.inf))
            hi[ix]=np.maximum(hi[ix],np.where(valid,b,-np.inf))
    assert (found>0).all()
    valid=(~bad)&(lo>0)&np.isfinite(lo)&np.isfinite(hi)
    return np.where(valid,lo,np.nan),np.where(valid,hi,np.nan)

old=base.bounds_test
def audit(inc,out,truth,y,A,missing):
    ret=old(inc,out,truth,y,A,missing)
    lo,hi=exact_bounds(A,np.where(missing,np.inf,A),y)
    outer_l,outer_u=base.bound_reference(inc,out,y,A,missing)
    oldvalid=np.isfinite(outer_l)&np.isfinite(outer_u)
    valid=np.isfinite(lo)&np.isfinite(hi)
    # Safe old bounds must enclose the new sharp bounds whenever old is defined.
    assert np.all(~oldvalid|(valid&(lo>=outer_l-1e-7)&(hi<=outer_u+1e-7)))
    ref,_=base.peer_ref(truth,y)
    ref=np.broadcast_to(ref,lo.shape)
    assert np.all(~valid|(np.isfinite(ref)&(lo<=ref+1e-7)&(hi>=ref-1e-7)))
    ret['exact_reference_available']=int(valid.sum())
    for q in base.CUTS:
        tag=str(int(q*100))
        below=valid&(y[None,:]<q*lo)
        above=valid&(y[None,:]>=q*hi)
        truthflag=y[None,:]<q*ref
        wrong=(below&~truthflag)|(above&truthflag)
        assert not wrong.any()
        assert int((below|above).sum())>=ret['flag'+tag+'_resolved']
        ret['exact_flag'+tag+'_resolved']=int((below|above).sum())
        ret['exact_flag'+tag+'_wrong']=int(wrong.sum())
    return ret
base.bounds_test=audit

def evaluate(test,ids,site):
    res=base.evaluate(test,ids,site)
    res['state']='R65_EXACT_FEASIBLE_SHORTLIST_RESEARCH_ONLY'
    res['limits'].append('Exact subset feasibility within independent nonnegative completion intervals; possible empty or zero reference HOLD. Source numeric tolerance inherited. No field diagnosis.')
    print('R65_EXACT',site,json.dumps(res['conditional_flags']),flush=True)
    return res

if __name__=='__main__':
    import r55_pmedc_paired_bounds_original_source as src
    a=argparse.ArgumentParser();a.add_argument('--source',required=True);a.add_argument('--out',required=True);args=a.parse_args()
    months=src.read_months(args.source)
    assert len(months)==79 and src.BLOB=='5611277efdd581bb839ec380239846a43ebe0ba7'
    res=evaluate([(r['month'],r['days']) for r in months[55:]],[str(i) for i in range(1,15)],'MORE-EU')
    Path(args.out).mkdir(parents=True,exist_ok=True)
    Path(args.out,'more_eu_r65_exact.json').write_text(json.dumps(res,indent=2)+'\n')
