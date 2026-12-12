#!/usr/bin/env python3
"""Exact, synthetic-data-compatible decision diagnostics (standard library only).

Public companion to the finite-menu mathematical methods. These are portable
implementations, not the original private empirical replay scripts. Values are
fractions in [0,1], unless a function says otherwise. Caller must establish
compatible additive contributions and the admissible uncertainty domain.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import ceil, floor


def q(x):
    if isinstance(x, bool):
        raise ValueError('Boolean is not a rational quantity')
    return F(str(x))


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def unit(x):
    x = q(x)
    require(0 <= x <= 1, 'Value must be in [0,1]')
    return x


def subsets(n, retained=()):
    require(type(n) is int and 1 <= n <= 12, 'Use 1-12 fractions for exhaustive diagnostics')
    a = frozenset(retained)
    require(all(type(i) is int and 0 <= i < n for i in a), 'Invalid retained index')
    return [s for k in range(1, n+1) for s in combinations(range(n), k) if a <= set(s)]


def contribution_box(values):
    """Scalar q, (lo,hi), or None (independently unbounded nonnegative).
    A positive possible known subtotal is required. Bounds need not be calibrated.
    """
    out = []
    for x in values:
        if x is None:
            out.append(None)
            continue
        lo, hi = (map(q, x) if isinstance(x, (tuple,list)) else (q(x),q(x)))
        require(0 <= lo <= hi, 'Invalid nonnegative contribution interval')
        out.append((lo, hi))
    require(bool(out) and sum(x[1] for x in out if x is not None) > 0,
            'No positive possible known reference subtotal; abstain')
    return out


def coverage_bounds(values, selected):
    """Exact marginal infimum/supremum on an independent contribution box.
    Unbounded coordinates yield closure endpoints, not necessarily attained.
    Zero-total states are excluded. No joint multi-target attainability claim.
    """
    v = contribution_box(values)
    a = frozenset(selected)
    require(all(type(i) is int and 0 <= i < len(v) for i in a), 'Invalid selection')
    b = set(range(len(v))) - a
    def total(indices, side):
        return sum((v[i][side] for i in indices if v[i] is not None), F(0))
    al, ah, bl, bh = total(a,0), total(a,1), total(b,0), total(b,1)
    lo = F(0) if any(v[i] is None for i in b) else (al/(al+bh) if al+bh else F(1))
    hi = F(1) if any(v[i] is None for i in a) else (ah/(ah+bl) if ah+bl else F(0))
    return lo, hi


def coverage_vectors(targets, bound='lower', retained=()):
    """Return one vector per physical selection in a declared target order.
    'upper' is only a marginal necessary test; 'lower' is fixed-set sufficiency.
    """
    require(bool(targets), 'Declare at least one target')
    n = len(targets[0])
    require(all(len(t) == n for t in targets), 'Mismatched menus')
    require(bound in ('lower','upper'), 'Use lower or upper')
    j = int(bound == 'upper')
    return {s: tuple(coverage_bounds(t,s)[j] for t in targets) for s in subsets(n,retained)}


def _vectors(vectors):
    require(bool(vectors), 'No candidate sets')
    v = {tuple(s): tuple(unit(x) for x in vs) for s,vs in vectors.items()}
    d = len(next(iter(v.values())))
    require(d > 0 and all(len(x)==d for x in v.values()), 'Mismatched target vectors')
    require(all(s and tuple(sorted(set(s)))==s and all(type(i) is int and i>=0 for i in s) for s in v),
            'Use sorted unique nonnegative integer selection labels')
    return v


def dominates(a,b):
    # Same strict componentwise dominance as the archived target-vector audit.
    return a != b and all(x >= y for x,y in zip(a,b))


def pareto(vectors):
    """Per-count Pareto labels, including all labels with equal maximal vector."""
    v = _vectors(vectors)
    return {s:x for s,x in v.items() if not any(len(t)==len(s) and dominates(y,x) for t,y in v.items())}


def goal_analysis(vectors, requirements):
    """Exact full-vector vs all tied common raw max-min winners at each count.
    Input may be a restricted family, but only supplied alternatives are compared.
    No monotonicity assumption on the restricted comparator.
    """
    v = _vectors(vectors)
    tau = tuple(unit(x) for x in requirements)
    require(len(tau)==len(next(iter(v.values()))), 'Mismatched requirements')
    byk = {}
    for s,x in v.items():
        byk.setdefault(len(s),{})[s] = x
    full, restricted, winners = {}, {}, {}
    for k, rows in sorted(byk.items()):
        best = max(map(min,rows.values()))
        winners[k] = tuple(sorted(s for s,x in rows.items() if min(x)==best))
        full[k] = tuple(sorted(s for s,x in rows.items() if all(y>=t for y,t in zip(x,tau))))
        restricted[k] = tuple(s for s in full[k] if s in winners[k])
    f = next((k for k,x in full.items() if x),None)
    r = next((k for k,x in restricted.items() if x),None)
    return dict(full_minimum=f, restricted_minimum=r, full_pass=full,
                restricted_pass=restricted, raw_maxmin_winners=winners,
                frontier=pareto(v))


def membership(value, a, b):
    x,a,b = map(unit,(value,a,b))
    require(a<b,'Require lower anchor < upper anchor')
    return min(F(1),max(F(0),(x-a)/(b-a)))


def alpha_thresholds(anchors, alpha):
    alpha=unit(alpha)
    anchors=[tuple(map(unit,ab)) for ab in anchors]
    require(bool(anchors) and all(a<b for a,b in anchors),'Invalid membership anchors')
    return tuple(a+alpha*(b-a) if alpha else F(0) for a,b in anchors)


def mapping_frontiers(maps):
    """Map -> same selection -> lower coverage vector. Exact finite certificate
    frontiers F(k) and H(k); true robust equivalence only for exact lower bounds.
    Mapping is revealed before choosing fractions; no scenario probabilities.
    """
    require(bool(maps),'At least one mapping required')
    vs={m:_vectors(v) for m,v in maps.items()}
    first=next(iter(vs.values()))
    require(all(set(v)==set(first) and all(len(v[s])==len(first[s]) for s in first) for v in vs.values()),
            'Mappings must share selection labels and target dimensions')
    envelope={s:tuple(min(v[s][j] for v in vs.values()) for j in range(len(x))) for s,x in first.items()}
    rows={}
    for k in sorted(set(map(len,first))):
        ss=[s for s in first if len(s)==k]
        local={m:max(min(v[s]) for s in ss) for m,v in vs.items()}
        fixed=max(min(envelope[s]) for s in ss)
        revealed=min(local.values())
        rows[k]={'fixed':fixed,'revealed':revealed,'local':local,
                 'fixed_witnesses':tuple(sorted(s for s in ss if min(envelope[s])==fixed)),
                 'map_witnesses':{m:tuple(sorted(s for s in ss if min(vs[m][s])==z)) for m,z in local.items()},
                 'resolution_interval':(fixed,revealed) if fixed<revealed else None}
    return rows,envelope


def contrast_bounds(known, coefficients):
    """Sharp closure for (sum d_j q_j)/(sum q_j), fixed known q and independent
    nonnegative uncapped missing q. None is unknown, never imputed as zero.
    """
    values=[None if x is None else q(x) for x in known]
    d=tuple(coefficients)
    require(len(values)==len(d) and all(x in (-1,0,1) and type(x) is int for x in d),'Invalid contrast coefficients')
    require(all(x is None or x>=0 for x in values),'Negative contribution')
    T=sum((x for x in values if x is not None),F(0))
    require(T>0,'Positive known subtotal required')
    N=sum((c*x for c,x in zip(d,values) if x is not None),F(0))
    missing=[i for i,x in enumerate(values) if x is None]
    endpoints=[N/T]+[F(d[i]) for i in missing]
    relevant=tuple(i for i in missing if N!=d[i]*T or any(d[j]!=d[i] for j in missing))
    return dict(lower=min(endpoints),upper=max(endpoints),relevant=relevant)


def regret_cap(values, selected, masses, epsilon, challengers=None):
    """S13: maximal common missing-concentration cap for every admissible
    same-count challenger, on an independent rectangle. Inventory-normalized
    loss, not oracle-relative regret. None cap means no finite restriction.
    """
    v=contribution_box(values); n=len(v); w=tuple(map(q,masses)); e=unit(epsilon)
    require(len(w)==n and all(x>0 for x in w) and e<1,'Invalid mass or tolerance')
    a=frozenset(selected); require(a and all(type(i) is int and 0<=i<n for i in a),'Invalid selection')
    if challengers is None: challengers=combinations(range(n),len(a))
    caps=[]; count=0
    for challenger in challengers:
        b=frozenset(challenger);require(len(b)==len(a) and all(type(i) is int and 0<=i<n for i in b),'Invalid challenger')
        count+=1; A=B=F(0)
        for i,x in enumerate(v):
            c=F(int(i in b)-int(i in a))-e
            if x is None:B+=max(F(0),c)*w[i]
            else:A+=c*x[int(c>0)]
        if A>0:return {'state':'impossible_at_zero_cap','cap':None}
        if B>0:caps.append(-A/B)
    require(count>0,'No challengers')
    return {'state':'finite_cap' if caps else 'no_finite_restriction','cap':min(caps) if caps else None}


def aggregate_count_bounds(n, intervals, threshold):
    """Sharp historical joint-count endpoints from target-wise mean intervals.
    Inputs on [0,1], n matched equally weighted records, arbitrary cross-target
    dependence, no spread constraints. Not an observed count or forecast.
    """
    t=unit(threshold)
    require(type(n) is int and n>0 and 0<t<1 and bool(intervals),'Invalid count/threshold')
    fail=[]; success=[]
    for l,u in intervals:
        l,u=map(unit,(l,u));require(l<=u,'Reversed mean interval')
        fail.append(max(0,min(n,ceil(n*(1-l)/(1-t))-1)))
        success.append(min(n,floor(n*u/t)))
    return max(0,n-sum(fail)),min(success)


def next_ordinal(masses, measured):
    """Exploratory S7.2 next-fraction rule; no unseen chemistry input.
    measured maps zero-based ascending size rank to measured concentration vector.
    Tie order: nearest/finer donor; greatest predicted min coverage, mass, finer.
    Returns next index and predicted (not certified) min coverage, or abstains.
    """
    w=tuple(map(q,masses)); n=len(w)
    require(n>0 and all(x>0 for x in w) and bool(measured),'Positive masses and measured chemistry required')
    require(all(type(i) is int and 0<=i<n for i in measured),'Invalid measured index')
    z={i:tuple(map(q,v)) for i,v in measured.items()};d=len(next(iter(z.values())))
    require(d>0 and all(len(v)==d and all(x>=0 for x in v) for v in z.values()),'Invalid chemical vectors')
    pred=[z[min(z,key=lambda j:(abs(j-i),j))] for i in range(n)]
    totals=[sum(w[i]*pred[i][t] for i in range(n)) for t in range(d)]
    if not all(x>0 for x in totals) or len(z)==n:return None
    def score(i):return min(sum(w[j]*pred[j][t] for j in set(z)|{i})/totals[t] for t in range(d))
    i=max((i for i in range(n) if i not in z),key=lambda i:(score(i),w[i],-i))
    return i,score(i)
