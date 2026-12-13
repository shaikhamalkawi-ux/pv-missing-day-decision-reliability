"""Synthetic-only adapter for the conditional counter enclosure (Appendix N).
Requires separately qualified same-counter identity, clock offsets, continuity,
nonnegative generation, supported power cap and display allowance. This function
cannot qualify a meter or establish a physical power or error bound.
"""
from fractions import Fraction as F

def counter_bounds(start, end, offset_start, offset_end, power_cap, allowance):
    """Inputs kWh, hours, kW, kWh; returns a closed kWh interval."""
    a,b,da,db,p,e=map(F,(start,end,offset_start,offset_end,power_cap,allowance))
    if min(a,b,da,db,p,e)<0 or b<a:
        raise ValueError('Invalid nonnegative counter evidence or negative increment')
    delta=b-a
    return max(F(0),delta-p*db-e),delta+p*da+e

def intersect_daily(lower, upper, counter):
    l=max(F(lower),counter[0]); u=counter[1] if upper is None else min(F(upper),counter[1])
    if l>u: raise ValueError('Conflicting evidence; do not issue a certificate')
    return l,u
