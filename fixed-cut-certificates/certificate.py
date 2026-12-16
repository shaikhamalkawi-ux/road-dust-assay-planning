"""Map-envelope and fixed-cut certificates (S19--S20).
Generic input; no empirical values. Fraction arithmetic; None means an uncapped upper bound.
The declared ramp domain is 0 < a < b < 1 and all target boxes have a positive lower subtotal.
"""
from fractions import Fraction as F
from itertools import combinations

def evaluate(maps, plan, boxes, ramps, alpha):
    """Return sharp score endpoint pairs and exact fixed-cut class bounds.
    maps: list of positive mass vectors, one vector per alternative map.
    boxes: target x physical bin matrix of (lo,hi) pairs; hi=None for +infinity.
    ramps: target-specific (a,b). Class 0=all fail; 1=map-dependent; 2=all pass.
    All maps share the same concentrations. Input numbers are rational strings or integers.
    """
    maps = [tuple(map(F, m)) for m in maps]
    boxes = [[(F(lo), None if hi is None else F(hi)) for lo, hi in row] for row in boxes]
    ramps = [(F(a), F(b)) for a,b in ramps]; alpha=F(alpha)
    if not maps or not maps[0] or not boxes or len(boxes)!=len(ramps):
        raise ValueError("nonempty, consistent maps, targets, and ramps required")
    n=len(maps[0]); J=set(range(n)); A=set(plan)
    if not A or not A < J or not 0<=alpha<=1:
        raise ValueError("plan must be a nonempty proper subset; alpha in [0,1]")
    if any(len(m)!=n or any(w<=0 for w in m) for m in maps):
        raise ValueError("positive, dimensionally consistent mass maps required")
    if any(len(row)!=n or any(lo<0 or (hi is not None and hi<lo) for lo,hi in row)
           or not any(lo>0 for lo,hi in row) for row in boxes):
        raise ValueError("valid nonnegative box and positive lower subtotal required")
    if any(not 0<a<b<1 for a,b in ramps):
        raise ValueError("use interior ramps 0<a<b<1")
    def ratio(w, row, upper):
        v=[hi if (j in A)==upper else lo for j,(lo,hi) in enumerate(row)]
        if any(x is None for x in v):
            return F(int(upper))
        q=[x*y for x,y in zip(w,v)]
        return sum(q[j] for j in A)/sum(q)
    def membership(q,a,b): return max(F(0), min(F(1),(q-a)/(b-a)))
    map_lo=[]; map_hi=[]; map_always=[]; map_possible=[]
    for w in maps:
        L=[]; U=[]; always=[]; possible=[]
        for row,(a,b) in zip(boxes,ramps):
            L.append(membership(ratio(w,row,False),a,b))
            U.append(membership(ratio(w,row,True),a,b))
            tau=a+alpha*(b-a)
            def margin_pass(upper):
                z=F(0)
                for j,(lo,hi) in enumerate(row):
                    k=(F(j in A)-tau)*w[j]
                    v=hi if (k>0)==upper else lo
                    if v is None: return upper
                    z+=k*v
                return z>=0
            always.append(alpha==0 or margin_pass(False))
            possible.append(alpha==0 or margin_pass(True))
        map_lo.append(min(L)); map_hi.append(min(U))
        map_always.append(all(always)); map_possible.append(all(possible))
    g=(min(map_lo),min(map_hi)); h=(max(map_lo),max(map_hi))
    lower=int(all(map_always))+int(any(map_always))
    upper=int(all(map_possible))+int(any(map_possible))
    assert lower==int(g[0]>=alpha)+int(h[0]>=alpha)
    assert upper==int(g[1]>=alpha)+int(h[1]>=alpha)
    return {"guaranteed":g,"possible":h,"class_bounds":(lower,upper),
            "binary_bounds":(int(all(map_always)),int(all(map_possible)))}
