"""R64R4 exact threshold replay, independent signed-margin cut tests.
No prospective optimization claim. Input and grid inherited; 0,1 are boundary tests.
Run: python threshold_audit.py [output_directory] (numpy required).
"""
import csv, itertools as it, collections as co, json, sys, hashlib
from pathlib import Path
from fractions import Fraction as F
import numpy as np
P=Path(__file__).resolve().parent; O=Path(sys.argv[1]) if len(sys.argv)>1 else P/'threshold_results'; O.mkdir(parents=True,exist_ok=True)
ledger=P/'input_ledger.csv'; assert hashlib.sha256(ledger.read_bytes()).hexdigest()=='ce981bbc7e9e4bb47a65ba66c4f51c6c6a5c789004d1e4921f984468687c818c'
T=('BPA','DBP','DEHP'); J=set(range(5)); anchors=[(F(7,10),F(4,5)),(F(7,10),F(9,10)),(F(4,5),F(9,10))]; cuts=[F(0),F(1,4),F(1,2),F(3,4),F(1)]
C={}; W=co.defaultdict(dict)
for r in csv.DictReader(ledger.open()):
 if r['domain']!='Warsaw2024':continue
 p,t,j=r['parent'],r['target'],int(r['order']); m=F(r['mass']); c=F(r['q'])/m
 assert m>0 and c>=0; assert C.setdefault((p,t,j),c)==c; assert W[p,r['scope']].setdefault(j,m)==m
maps={p:sorted({tuple(w[j] for j in sorted(J)) for (pp,_),w in W.items() if p==pp}) for p in sorted({k[0] for k in C})}; assert len(C)==60 and [len(m) for m in maps.values()]==[1,2,2,2]
prior={(r['parent'],r['plan'],r['known'],r['anchor']):r for r in csv.DictReader((P/'results/cases.csv').open())}; assert len(prior)==21600
masks=np.array(list(it.product(range(8),repeat=3))); costs=np.array([sum(int(x).bit_count() for x in a) for a in masks]); panel=(masks==masks[:,:1]).all(axis=1); pcost=np.array([int(a[0]).bit_count() for a in masks]); idx={tuple(a):i for i,a in enumerate(masks)}
# Finest-first reveals all three target records in finer remaining bins before next bin.
chain=[0]; state=[0]*3
for j in range(3):
 for t in range(3):state[t]|=1<<j;chain.append(idx[tuple(state)])
rows=[]; scorechecks=0;cutchecks=0;policychecks=0;examples={}
def join(x):return '|'.join(map(str,x))
def membership(v,a,b):return min(F(1),max(F(0),(v-a)/(b-a)))
for p,mm in maps.items():
 for k in (2,3):
  for plan in it.combinations(sorted(J),k):
   A=set(plan)
   for known in it.combinations(sorted(J),2):
    K=set(known); H=sorted(J-K); nm=len(mm)
    # Independent endpoint derivation: direct ratio of known weighted concentrations;
    # limits 0/1 iff an omitted/selected unknown can become unbounded.
    R=[K|{j for i,j in enumerate(H) if h&(1<<i)} for h in range(8)]
    ratios={}; margin={}
    for mi,w in enumerate(mm):
     for ti,t in enumerate(T):
      q={j:w[j]*C[p,t,j] for j in J}
      for h,r in enumerate(R):
       den=sum(q[j] for j in r); assert den>0; num=sum(q[j] for j in A&r); u=J-r
       ratios[mi,ti,h]=(F(0) if u-A else num/den,F(1) if u&A else num/den)
       for ai,(a,b) in enumerate(anchors):
        for zi,alpha in enumerate(cuts):
         tau=a+alpha*(b-a)
         # direct signed linear test of all completions and existence: known margin,
         # negative/positive coefficient in an unbounded coordinate gives -/+ infinity.
         z=sum((F(j in A)-tau)*q[j] for j in r)
         margin[mi,ti,h,ai,zi]=(alpha==0 or (not(u-A) and z>=0),alpha==0 or bool(u&A) or z>=0)
    # Batch the 27 anchor assignments and five cuts on a common 512-subset grid.
    AV=list(it.product(range(3),repeat=3)); avs=np.asarray(AV); M=np.arange(nm); S=np.arange(512)
    sv=[[[[tuple(membership(v,*ab) for v in ratios[m,t,h]) for h in range(8)] for ab in anchors] for t in range(3)] for m in range(nm)]
    vals=sorted({v for mm1 in sv for t in mm1 for a in t for h in a for v in h}); rank={v:i for i,v in enumerate(vals)}
    rv=np.array([[[[[rank[v] for v in h] for h in a] for a in t] for t in mm1] for mm1 in sv]);
    # [assignment,map,subset,target,endpoint]
    grid=np.stack([rv[M[None,:,None],t,avs[:,t,None,None],masks[None,None,:,t],:] for t in range(3)],axis=-2)
    # advanced indexing puts broadcast assignment and subset first; transpose if needed
    assert grid.shape==(27,nm,512,3,2),grid.shape
    ends=grid.min(axis=3); g=ends.min(axis=1); h=ends.max(axis=1); gs=[vals[x] for x in g[:,-1,0]]; hs=[vals[x] for x in h[:,-1,0]]
    old=[prior[p,join(plan),join(known),join(av)] for av in AV]
    assert all(gs[i]==F(x['score_min']) and hs[i]==F(x['score_max']) for i,x in enumerate(old))
    cg=g[:,:,0]==g[:,:,1]; ch=h[:,:,0]==h[:,:,1]; ce=cg&ch
    def cheapest(flag,c):return np.where(flag,c,99).min(axis=-1)
    for col,flag,c in [('minimum_worst',cg,costs),('minimum_best',ch,costs),('minimum_envelope',ce,costs),('minimum_panel_worst',cg&panel,pcost),('minimum_panel_envelope',ce&panel,pcost)]:assert np.array_equal(cheapest(flag,c),[int(x[col]) for x in old])
    scorechecks+=27*512
    for zi,alpha in enumerate(cuts):
     b=np.array([[[[margin[m,t,z,a,zi] for z in range(8)] for a in range(3)] for t in range(3)] for m in range(nm)])
     expanded=np.stack([b[M[None,:,None],t,avs[:,t,None,None],masks[None,None,:,t],:] for t in range(3)],axis=-2)
     assert expanded.shape==(27,nm,512,3,2),expanded.shape
     lo,hi=expanded[...,0],expanded[...,1]; ml,mh=lo.all(axis=3),hi.all(axis=3)
     gl,gu=ml.all(axis=1),mh.all(axis=1); hl,hu=ml.any(axis=1),mh.any(axis=1)
     cb=gl==gu; dc=gl.astype(int)+hl.astype(int); du=gu.astype(int)+hu.astype(int); ct=dc==du; klass=du
     threshold=sum(v<alpha for v in vals); gg=g>=threshold; hh=h>=threshold; directlo=gg[:,:,0].astype(int)+hh[:,:,0].astype(int); directhi=gg[:,:,1].astype(int)+hh[:,:,1].astype(int)
     assert np.array_equal(cb,gg[:,:,0]==gg[:,:,1]) and np.array_equal(ct,directlo==directhi) and np.array_equal(klass,directhi)
     assert ct[:,-1].all() and cb[:,-1].all() and all(klass[i,-1]==(2 if gs[i]>=alpha else 1 if hs[i]>=alpha else 0) for i in range(27)); cutchecks+=27*512
     def policy(done):
      state=np.zeros((27,3),dtype=int); n=np.zeros(27,dtype=int); inds=np.arange(27)
      for step in range(9):
       z=64*state[:,0]+8*state[:,1]+state[:,2]; active=~done[inds,z]
       if not active.any():break
       uncertain=(~ml[inds,:,z])&mh[inds,:,z]; weight=((~lo[inds,:,z,:])&hi[inds,:,z,:]&uncertain[:,:,None]).sum(axis=1)
       # j-major/t-minor lexicographic tie order, mask out known or inactive targets
       candidates=np.stack([np.where((state[:,t]&(1<<j))==0,weight[:,t],-1) for j in range(3) for t in range(3)],axis=1); chosen=candidates.argmax(axis=1); assert (candidates[inds,chosen][active]>0).all()
       state[inds[active],chosen[active]%3] |= 1<<(chosen[active]//3); n+=active
      z=64*state[:,0]+8*state[:,1]+state[:,2];assert done[inds,z].all();return n
     mb=cheapest(cb,costs); mt=cheapest(ct,costs); pb=cheapest(cb&panel,pcost); pt=cheapest(ct&panel,pcost); fb=cb[:,chain].argmax(axis=1); ft=ct[:,chain].argmax(axis=1); sb=policy(cb); st=policy(ct)
     assert np.all(mb<=mt) and np.all(mb<=np.minimum(fb,sb)) and np.all(mt<=np.minimum(ft,st)); policychecks+=54
     for i,av in enumerate(AV):
      oo=old[i]; assert mt[i]<=int(oo['minimum_envelope']) and mb[i]<=int(oo['minimum_worst']) and pb[i]<=pt[i]<=int(oo['minimum_panel_envelope'])
      row=dict(parent=p,plan=join(plan),known=join(known),anchor=join(av),alpha=str(alpha),map_count=nm,full_class=('fail','map-dependent','pass')[klass[i,-1]],full_nonzero_range=int(gs[i]<hs[i]),interior_worst=int(0<gs[i]<1),initial_binary=int(cb[i,0]),initial_threeway=int(ct[i,0]),binary_records=int(mb[i]),threeway_records=int(mt[i]),worst_records=int(oo['minimum_worst']),envelope_records=int(oo['minimum_envelope']),binary_panels=int(pb[i]),threeway_panels=int(pt[i]),worst_panels=int(oo['minimum_panel_worst']),envelope_panels=int(oo['minimum_panel_envelope']),finest_binary=int(fb[i]),screen_binary=int(sb[i]),finest_threeway=int(ft[i]),screen_threeway=int(st[i]),score_min=str(gs[i]),score_max=str(hs[i]))
      rows.append(row)
      if zi==2 and klass[i,-1]==1 and mt[i]<int(oo['minimum_envelope']) and 'map_dependent_example' not in examples:examples['map_dependent_example']=row
      if zi==2 and gs[i]<hs[i] and klass[i,-1]!=1 and 'nonzero_same_decision_example' not in examples:examples['nonzero_same_decision_example']=row
assert len(rows)==108000 and scorechecks==11059200 and cutchecks==55296000
with (O/'threshold_cases.csv').open('w') as f:writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
summary=[]
for cut in map(str,cuts):
 for p in ['all','1','2','3','4']:
  base=[r for r in rows if r['alpha']==cut and (p=='all' or p==r['parent'])]
  for strata in ['all','nonzero_range','interior_worst','map-dependent']:
   rr=[r for r in base if strata=='all' or (strata=='nonzero_range' and r['full_nonzero_range']) or (strata=='interior_worst' and r['interior_worst']) or (strata=='map-dependent' and r['full_class']=='map-dependent')]; n=len(rr)
   if not n:continue
   s=dict(alpha=cut,parent=p,stratum=strata,n=n,distinct_plan_aspiration=len({(r['parent'],r['plan'],r['anchor']) for r in rr}),pass_count=sum(r['full_class']=='pass' for r in rr),fail_count=sum(r['full_class']=='fail' for r in rr),dependent_count=sum(r['full_class']=='map-dependent' for r in rr),initial_binary=sum(r['initial_binary'] for r in rr),initial_threeway=sum(r['initial_threeway'] for r in rr),threeway_less_envelope=sum(r['threeway_records']<r['envelope_records'] for r in rr),threeway_panels_less_envelope=sum(r['threeway_panels']<r['envelope_panels'] for r in rr),binary_less_worst=sum(r['binary_records']<r['worst_records'] for r in rr))
   for mode in ['binary','threeway']:
    s['screen_wins_'+mode]=sum(r['screen_'+mode]<r['finest_'+mode] for r in rr);s['screen_loses_'+mode]=sum(r['screen_'+mode]>r['finest_'+mode] for r in rr)
   for col in ['binary_records','threeway_records','worst_records','envelope_records','binary_panels','threeway_panels','worst_panels','envelope_panels','finest_binary','screen_binary','finest_threeway','screen_threeway']:s['mean_'+col]=sum(r[col] for r in rr)/n
   summary.append(s)
with (O/'threshold_summary.csv').open('w') as f:writer=csv.DictWriter(f,fieldnames=list(summary[0]));writer.writeheader();writer.writerows(summary)
qa=dict(status='PASS',parents=4,distinct_base_plan_aspiration=2160,base_masked_cases=len(prior),cut_cases=len(rows),score_subset_checks=scorechecks,cut_subset_checks=cutchecks,policy_replays=policychecks,exact_rational=True,source_ledger_sha256=hashlib.sha256(ledger.read_bytes()).hexdigest(),examples=examples,scope='Repeated deterministic scenarios, not new measurements; independently implemented signed margin vs score-corner verification; common archived ledger.')
(O/'threshold_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2));print(*[s for s in summary if s['parent']=='all' and s['stratum'] in ['all','nonzero_range','map-dependent']],sep='\n')
