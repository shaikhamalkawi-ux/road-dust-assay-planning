import csv,json,itertools as it,hashlib,collections as co,sys
from pathlib import Path
from fractions import Fraction as F
import numpy as np
P=Path(__file__).resolve().parent; SRC=P/'input_ledger.csv'; OUT=Path(sys.argv[1]) if len(sys.argv)>1 else P/'results'; OUT.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='ce981bbc7e9e4bb47a65ba66c4f51c6c6a5c789004d1e4921f984468687c818c'
T=['BPA','DBP','DEHP']; J=range(5); Q=range(8); anchors=[(F(7,10),F(4,5)),(F(7,10),F(9,10)),(F(4,5),F(9,10))]
conc=co.defaultdict(set); mass=co.defaultdict(dict)
for r in csv.DictReader(SRC.open()):
 if r['domain']!='Warsaw2024':continue
 p,j,t,m=r['parent'],int(r['order']),r['target'],F(r['mass']); assert m>0
 conc[p,t,j].add(F(r['q'])/m); k=(p,r['scope']); assert j not in mass[k] or mass[k][j]==m; mass[k][j]=m
assert len(conc)==60 and all(len(x)==1 for x in conc.values())
C={k:next(iter(v)) for k,v in conc.items()}; maps={p:sorted({tuple(v[j] for j in J) for (pp,s),v in mass.items() if pp==p}) for p in sorted({k[0] for k in conc})}
assert [len(v) for v in maps.values()]==[1,2,2,2]
mask=np.array(list(it.product(Q,repeat=3))); cost=np.array([sum(int(x).bit_count() for x in a) for a in mask]); pcost=np.array([int(a[0]|a[1]|a[2]).bit_count() for a in mask]); ispanel=np.all(mask==mask[:,:1],axis=1); idx={tuple(m):i for i,m in enumerate(mask)}
def bounds(p,t,m,A,K,H,h):
 R=K|{j for i,j in enumerate(H) if h>>i&1}; qs={j:m[j]*C[p,t,j] for j in R}; total=sum(qs.values()); assert total>0
 sel=sum(qs[j] for j in R&A); unknown=set(J)-R
 return F(0) if unknown-A else sel/total,F(1) if unknown&A else sel/total
def mu(x,a):return max(F(0),min(F(1),(x-a[0])/(a[1]-a[0])))
rows=[]; checks=0
for p,mm in maps.items():
 for k in [2,3]:
  for plan in it.combinations(J,k):
   A=set(plan)
   for kp in it.combinations(J,2):
    K=set(kp);H=sorted(set(J)-K)
    ep=[[[bounds(p,t,m,A,K,H,h) for h in Q] for t in T] for m in mm]
    v=[[[[tuple(mu(x,a) for x in e) for e in et] for a in anchors] for et in em] for em in ep]
    for av in it.product(range(3),repeat=3):
     u=[[v[b][t][av[t]] for t in range(3)] for b in range(len(mm))]
     refs=[min(z[7][0] for z in um) for um in u]; L=min(refs); U=max(refs)
     # Exact comparisons (Fractions); Boolean grid of all physical reveal subsets.
     def grid(s,side):
      a=np.array([[[z[h][side]>=s if side==0 else z[h][side]<=s for h in Q] for z in um] for um in u]);return np.array([np.stack([a[b,t,mask[:,t]] for t in range(3)],axis=1) for b in range(len(mm))])
     a,b,c,d=grid(L,0),grid(L,1),grid(U,0),grid(U,1)
     lowpass=a.all(axis=(0,2)) & b.any(axis=(0,2)); highpass=c.all(axis=2).any(axis=0) & d.any(axis=2).all(axis=0); joint=lowpass&highpass
     # Independently compute endpoint ranks, preserving exact equality; test all subsets.
     vals=sorted({x for um in u for z in um for pair in z for x in pair}); rank={x:i for i,x in enumerate(vals)}
     er=np.array([[[[rank[x] for x in pair] for pair in z] for z in um] for um in u]);g=np.array([np.stack([er[b,t,mask[:,t],:] for t in range(3)],axis=1) for b in range(len(mm))]).min(axis=2)
     mn=g.min(axis=0); mx=g.max(axis=0); directL=(mn==rank[L]).all(axis=1); directU=(mx==rank[U]).all(axis=1)
     assert np.array_equal(lowpass,directL) and np.array_equal(highpass,directU);checks+=len(mask)
     assert np.all(mn[:,0]<=rank[L]) and np.all(mn[:,1]>=rank[L]) and np.all(mx[:,0]<=rank[U]) and np.all(mx[:,1]>=rank[U])
     minL=int(cost[lowpass].min());minU=int(cost[highpass].min());minJ=int(cost[joint].min());minP=int(pcost[joint&ispanel].min());minPL=int(pcost[lowpass&ispanel].min());assert max(minL,minU)<=minJ<=9 and minP<=3
     def fine_replay(envelope):
      state=[0]*3;steps=0
      for j in range(3):
       for t in range(3):
        z=idx[tuple(state)]
        if mn[z,0]==mn[z,1] and (not envelope or mx[z,0]==mx[z,1]):return steps
        state[t]|=1<<j;steps+=1
      return steps
     fine=fine_replay(True);robustfine=fine_replay(False)
     state=[0]*3;screened=0
     while True:
      z=idx[tuple(state)]
      if mn[z,0]==mn[z,1]:break
      upper=min(um[t][state[t]][1] for um in u for t in range(3))
      choices=[(t,j) for t in range(3) for j in range(3) if not state[t]>>j&1 and min(um[t][state[t]][0] for um in u)<upper];assert choices
      t,j=min(choices,key=lambda z:(min(um[z[0]][state[z[0]]][1] for um in u),z[1],z[0]));state[t]|=1<<j;screened+=1
     assert screened>=minL and minJ<=fine and minL<=robustfine
     rows.append(dict(parent=p,map_count=len(mm),plan='|'.join(map(str,plan)),known='|'.join(map(str,kp)),anchor='|'.join(map(str,av)),score_min=str(L),score_max=str(U),ambiguity=L<U,interior_min=0<L<1,interior_max=0<U<1,minimum_worst=minL,minimum_best=minU,minimum_envelope=minJ,minimum_panel_envelope=minP,minimum_panel_worst=minPL,finest_envelope=fine,finest_worst=robustfine,screened_worst=screened,initial_identified=minJ==0))
assert len(rows)==21600
with (OUT/'cases.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary=[]
for p in ['all','ambiguous_parents','1','2','3','4']:
 rr=[r for r in rows if p=='all' or (p=='ambiguous_parents' and r['map_count']>1) or r['parent']==p]
 for st in ['all','nondegenerate','interior_worst','interior_either']:
  r=[x for x in rr if st=='all' or (st=='nondegenerate' and x['ambiguity']) or (st=='interior_worst' and x['interior_min']) or (st=='interior_either' and (x['interior_min'] or x['interior_max']))];n=len(r)
  if not n:continue
  out=dict(parent=p,stratum=st,n=n,ambiguity=sum(x['ambiguity'] for x in r),mean_width=float(sum(F(x['score_max'])-F(x['score_min']) for x in r)/n),full_envelope=sum(x['minimum_envelope']==9 for x in r),envelope_less_than9=sum(x['minimum_envelope']<9 for x in r),worst_less_than9=sum(x['minimum_worst']<9 for x in r),panel_envelope_less_than3=sum(x['minimum_panel_envelope']<3 for x in r),panel_worst_less_than3=sum(x['minimum_panel_worst']<3 for x in r),envelope_cost_more_than_worst=sum(x['minimum_envelope']>x['minimum_worst'] for x in r),screened_worst_beats_fine=sum(x['screened_worst']<x['finest_worst'] for x in r),screened_worst_loses_fine=sum(x['screened_worst']>x['finest_worst'] for x in r))
  for col in ['minimum_worst','minimum_best','minimum_envelope','minimum_panel_envelope','minimum_panel_worst','finest_envelope','finest_worst','screened_worst']:out[col+'_mean']=sum(x[col] for x in r)/n
  summary.append(out)
with (OUT/'summary.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
qa=dict(status='PASS',parents=4,chemical_records=60,unique_local_maps={p:len(m) for p,m in maps.items()},scenarios=len(rows),map_envelope_predicate_vs_direct_endpoint_checks=checks,score_comparisons_exact_rational=True,full_score_mapping_ambiguity_count=sum(x['ambiguity'] for x in rows),data_sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(),no_new_measurements=True)
(OUT/'QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2));print(*[r for r in summary if r['parent'] in ['all','ambiguous_parents']],sep='\n')
