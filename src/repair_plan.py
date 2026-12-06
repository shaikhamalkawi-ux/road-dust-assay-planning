#!/usr/bin/env python3
"""Reference-only fixed-set repair. Standard library; no trained model.
Usage: python repair_plan.py INPUT.json [OUTPUT.json]
Input: ordered fraction ids, already_assayed, named target thresholds, optional
compatible reference contributions q/lo/hi or null. Null is NOT zero. Unknown
reference data produce no performance claim. Not a laboratory stopping rule.
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json,sys

def check(c,m):
 if not c:raise ValueError(m)
def frac(v):
 check(type(v)!=bool,'Boolean is not a rational number')
 try:return F(str(v))
 except (TypeError,ValueError,ZeroDivisionError) as e:raise ValueError('Invalid finite rational') from e

def repair(data):
 check(isinstance(data,dict),'Input must be an object')
 bins=data.get('fractions');check(isinstance(bins,list) and 1<=len(bins)<=15,'1 to 15 fractions required')
 check(all(isinstance(b,dict) and isinstance(b.get('id'),str) and b['id'].strip() for b in bins),'Each fraction needs a nonempty id')
 ids=[b['id'] for b in bins];n=len(ids);check(len(set(ids))==n,'Duplicate ids')
 a=data.get('already_assayed');check(isinstance(a,list) and all(isinstance(x,str) and x in ids for x in a) and len(set(a))==len(a),'Already-assayed ids must be unique members of the menu')
 A=frozenset(ids.index(x) for x in a);k=len(A)
 t=data.get('targets');check(isinstance(t,dict) and t and all(isinstance(x,str) and x.strip() for x in t),'Declare named targets');t={x:frac(y) for x,y in t.items()};check(all(0<y<=1 for y in t.values()),'Target requirements must lie in (0,1]')
 refs=data.get('reference_contributions',{});check(isinstance(refs,dict) and set(refs)<=set(t),'Invalid reference targets');V={}
 for target in t:
  vv=refs.get(target)
  if vv is None:continue
  check(isinstance(vv,list) and len(vv)==n,'Reference length mismatch')
  v=[]
  for x in vv:
   if x is None:v.append(None);continue
   if isinstance(x,dict):
    check('q' in x,'Reference q required');q=frac(x['q']);lo=frac(x.get('lo',x['q']));hi=frac(x.get('hi',x['q']))
   else:q=lo=hi=frac(x)
   check(0<=lo<=q<=hi,'Require 0 <= lo <= q <= hi');v.append((q,lo,hi))
  if sum((x[0] for x in v if x is not None),F(0))>0:V[target]=v
 result={'example_status':data.get('example_status','not declared; user must verify provenance'),'scope':'Historical or otherwise compatible reference only; physical fraction count, not chemical procedure count or cost. No prospective guarantee or instruction to stop or assay a witness.','already_assayed':a,'target_requirements_exact':{x:str(y) for x,y in t.items()},'unmeasured_candidates':[x for i,x in enumerate(ids) if i not in A],'additional_count_bounds':None,'reference_only_witness':None}
 if set(V)!=set(t):result.update(state='reference_not_evaluable',missing_reference_targets=sorted(set(t)-set(V)));return result
 complete=all(all(x is not None for x in v) for v in V.values())
 def bounds(v,s):
  a=[x for i,x in enumerate(v) if i in s];b=[x for i,x in enumerate(v) if i not in s]
  def total(xs,j):return sum((x[j] for x in xs if x is not None),F(0))
  def rt(x,y,kind):
   # For a zero corner, use the one-sided closure over the positive-total domain.
   if x+y:return x/(x+y)
   if kind=='lo':return F(0) if any(z is not None and z[2]>0 for z in b) else F(1)
   return F(1) if any(z is not None and z[2]>0 for z in a) else F(0)
  return (rt(total(a,0),total(b,0),'lo') if None not in a+b else None,F(0) if None in b else rt(total(a,1),total(b,2),'lo'),F(1) if None in a else rt(total(a,2),total(b,1),'hi'))
 sets=[frozenset(s) for j in range(1,n+1) for s in combinations(range(n),j)]
 def witnesses(j,contained):
  return next((s for s in sets if (not contained or A<=s) and all((b:=bounds(V[x],s)[j]) is not None and b>=h for x,h in t.items())),None)
 fresh=[witnesses(j,False) for j in range(3)];extend=[witnesses(j,True) for j in range(3)]
 def length(s):return None if s is None else len(s)
 fl=list(map(length,fresh));el=list(map(length,extend));check(el[2]<=el[1] and fl[2]<=fl[1],'Internal count interval failure')
 result.update(state='retrospective_reference_only',point_additional_count=el[0]-k if complete else None,additional_count_bounds={'optimistic_lower':el[2]-k,'sufficient_fixed_upper':el[1]-k},fresh_count_bounds={'optimistic_lower':fl[2],'sufficient_fixed_upper':fl[1]},commitment_overhead_point=el[0]-max(k,fl[0]) if complete else None,commitment_overhead_certified=el[2]>max(k,fl[1]),one_more_state='sufficient_fixed_repair' if el[1]<=k+1 else 'impossible_with_one_more' if el[2]>k+1 else 'unresolved',reference_only_witness=[ids[i] for i in sorted(extend[1]-A)])
 return result
if __name__=='__main__':
 r=json.dumps(repair(json.loads(Path(sys.argv[1]).read_text())),indent=2)+'\n'
 if len(sys.argv)>2:Path(sys.argv[2]).write_text(r)
 else:print(r,end='')
