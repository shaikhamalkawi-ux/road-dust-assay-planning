#!/usr/bin/env python3
"""Offline, standard-library fraction planning aid; no trained model.
Usage: python plan_fraction_panel.py INPUT.json [OUTPUT.json]
References must be normalized-compatible nonnegative contributions or null.
No chemistry: return pre-assay choices only, not estimated capture/count.
"""
import json,sys,itertools
from fractions import Fraction as F
from pathlib import Path

def require(condition, message):
 if not condition: raise ValueError(message)

def rational(value, label):
 require(not isinstance(value,bool), label + ': Boolean is not a number')
 try: return F(str(value))
 except (ValueError,ZeroDivisionError,TypeError) as e: raise ValueError(label + ': invalid finite rational') from e

def plan(data):
 require(isinstance(data,dict), 'Input must be an object')
 bins=data.get('fractions');require(isinstance(bins,list) and 1<=len(bins)<=15,'Provide 1–15 fractions in ascending size order')
 require(all(isinstance(b,dict) and isinstance(b.get('id'),str) and b['id'].strip() and 'mass' in b for b in bins),'Each fraction needs a nonempty string id and mass')
 names=[b['id'] for b in bins];n=len(bins);require(len(set(names))==n,'Fraction ids must be unique')
 k=data.get('budget');require(type(k) is int and 1<=k<=n,'Budget must be an integer between 1 and fraction count')
 targets=data.get('targets');require(isinstance(targets,dict) and targets and all(isinstance(t,str) and t.strip() for t in targets),'Specify nonempty named targets')
 th={t:rational(v,'Requirement '+t) for t,v in targets.items()};require(all(0<v<=1 for v in th.values()),'Requirements must be in (0,1]')
 ms=[rational(b['mass'],'Mass '+b['id']) for b in bins];require(all(m>0 for m in ms),'Masses must be positive')
 ix=range(n);orders={'mass':sorted(ix,key=lambda i:(-ms[i],i)),'finest':list(ix)}
 proxy_present=[b.get('proxy_score') is not None for b in bins]
 require(all(proxy_present) or not any(proxy_present),'Proxy scores must be complete or omitted for the entire menu')
 if all(proxy_present):
  ps=[rational(b['proxy_score'],'Proxy '+b['id']) for b in bins];require(all(x>=0 for x in ps),'Proxy scores must be nonnegative');orders['proxy']=sorted(ix,key=lambda i:(-ps[i],i))
 references=data.get('reference_contributions',{});require(isinstance(references,dict),'Reference contributions must be an object');require(set(references)<=set(th),'Reference target not declared');vals={}
 for t in th:
  v=references.get(t)
  if v is None:continue
  require(isinstance(v,list) and len(v)==n,'Reference vector length mismatch: '+t);vv=[]
  for a in v:
   if a is None:vv.append(None);continue
   if isinstance(a,dict):
    require('q' in a,'Missing q in reference bound: '+t);q=rational(a['q'],t);l=rational(a.get('lo',a['q']),t+' lower');h=rational(a.get('hi',a['q']),t+' upper')
   else:q=l=h=rational(a,t)
   require(0<=l<=q<=h,'Require 0 <= lo <= q <= hi: '+t);vv.append((q,l,h))
  if sum(a[0] for a in vv if a is not None)>0:vals[t]=vv
 complete_ref=all(t in vals for t in th);complete_point=complete_ref and all(a is not None for t in th for a in vals[t]);sets=lambda k:list(itertools.combinations(ix,k));name=lambda s:[names[i] for i in s]
 def bounds(t,s):
  if t not in vals:return None
  a=vals[t];s=set(s);m={i for i in ix if a[i] is None};known=[i for i in ix if i not in m]
  def rt(x,y):
   l=sum(a[i][x] for i in known if i in s);r=sum(a[i][y] for i in known if i not in s)
   # If an entire corner is zero, the fixed-subset ratio is determined by which side can be positive.
   if l+r==0:return F(0) if x==1 and any(a[i][2]>0 for i in known if i not in s) else F(1) if x==1 else F(1) if any(a[i][2]>0 for i in known if i in s) else F(0)
   return l/(l+r)
  p=rt(0,0);l=rt(1,2);h=rt(2,1)
  return (p if not m else None,F(0) if m-s else l,F(1) if m&s else h)
 def exact(x):return None if x is None else str(x)
 def pct(x):return None if x is None else round(float(x*100),6)
 def record(s):
  out={}
  for t,h in th.items():
   b=bounds(t,s)
   if b is None:out[t]={'state':'reference_not_evaluable'};continue
   p,l,u=b;missing=[i for i in ix if vals[t][i] is None];out[t]={'point_pct':pct(p),'lower_pct':pct(l),'upper_pct':pct(u),'exact_point':exact(p),'exact_lower':exact(l),'exact_upper':exact(u),'exact_requirement':exact(h),'missing_in_selected':name([i for i in missing if i in s]),'missing_outside_selected':name([i for i in missing if i not in s]),'point_pass':None if p is None else p>=h,'state':'sufficient_under_declared_set' if l>=h else 'below_requirement_for_this_set' if u<h else 'unresolved'}
  return out
 def requirements(cands):
  if not complete_ref:return {'state':'reference_not_evaluable','point_count':None,'lower_count':None,'sufficient_fixed_count':None}
  res=[];w=[]
  for j in range(3):
   z=next((s for s in cands if all(bounds(t,s)[j] is not None and bounds(t,s)[j]>=h for t,h in th.items())),None);res.append(None if z is None else len(z));w.append(None if z is None else name(z))
  return dict(point_count=res[0],lower_count=res[2],sufficient_fixed_count=res[1],point_set=w[0],sufficient_fixed_set=w[1],state='retrospective_reference_only')
 result={'scope':'Retrospective planning; count is physical fractions, not assay cost. Requires user-verified identities, compatible chemical bases and positive reference totals. No prospective guarantee.','target_requirements_pct':{t:pct(v) for t,v in th.items()},'budget':k,'rules':{}}
 for rule,order in orders.items():
  s=tuple(sorted(order[:k]));r={'selected':name(s),'per_target':record(s),'requirements':requirements([tuple(sorted(order[:j])) for j in range(1,n+1)])}
  if k<n:r['next_fraction']=names[order[k]];r['after_one_more']=record(tuple(sorted(order[:k+1])))
  result['rules'][rule]=r
 subsets=[s for j in range(1,n+1) for s in sets(j)];result['reference_oracle']=requirements(subsets)
 # Same conservative certificates as R26 triage; no assertion of joint attainability.
 for rule,r in result['rules'].items():
  ref=result['reference_oracle'];pr=r['requirements'];lo=ref['lower_count'];hi=ref['sufficient_fixed_count'];rl=pr['lower_count'];rh=pr['sufficient_fixed_count']
  if not complete_ref: diagnosis='reference_not_evaluable';action='Record a physical plan only; obtain compatible reference evidence before making a coverage claim.'
  elif lo is not None and lo>k: diagnosis='capacity_limited';action='Consider a larger fraction count or a different declared requirement; every count-k subset fails at least one marginal upper test.'
  elif rh is not None and rh<=k: diagnosis='sufficient';action='The selected prefix meets all requirements throughout the declared reference domain; this is not a guarantee for a new specimen.'
  elif hi is not None and hi<=k and rl is not None and rl>k: diagnosis='ordering_limited';action='A fixed alternative is sufficient in the reference domain; investigate ordering before increasing count. The alternative uses reference chemistry.'
  else: diagnosis='unresolved';action='Withhold attainment and failure diagnosis; inspect missing references and bounds. Do not infer that an additional fraction necessarily resolves the uncertainty.'
  r['stress_diagnosis']=diagnosis;r['reference_action']=action
 if complete_point:
  ko=result['reference_oracle']['point_count'];single={t:min(len(s) for s in subsets if bounds(t,s)[0]>=h) for t,h in th.items()};result['individual_reference_minima']=single;result['common_set_extra_over_max_individual']=ko-max(single.values())
  for r in result['rules'].values():
   kp=r['requirements']['point_count'];r['point_diagnosis']='capacity_limited' if ko>k else 'passes' if kp<=k else 'ordering_limited';r['point_ordering_overhead']=kp-ko
 else:
  for r in result['rules'].values():r['point_diagnosis']='not_identified'
 return result
if __name__=='__main__':
 a=plan(json.loads(Path(sys.argv[1]).read_text()));s=json.dumps(a,indent=2)+'\n'
 if len(sys.argv)>2:Path(sys.argv[2]).write_text(s)
 else:print(s,end='')
