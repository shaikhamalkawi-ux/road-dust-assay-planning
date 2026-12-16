"""Independent finite box vertex checks on shared-map monotonicity, including tied map and target scores."""
import random,itertools as it,json
from fractions import Fraction as F
from pathlib import Path
rng=random.Random(35124); cases=160; vertices=0
for z in range(cases):
 n=3; nt=2; nm=3; A={0,2}; weights=[[rng.randint(1,9) for j in range(n)] for m in range(nm)]
 bounds=[(rng.randint(1,6),rng.randint(7,12)) for i in range(nt*n)]
 a=[(F(rng.randint(0,4),10),F(rng.randint(6,10),10)) for t in range(nt)]
 def score(x):
  allm=[]
  for w in weights:
   ts=[]
   for t in range(nt):
    q=[w[j]*x[t*n+j] for j in range(n)]; v=F(sum(q[j] for j in A),sum(q));ts.append(max(F(0),min(F(1),(v-a[t][0])/(a[t][1]-a[t][0]))))
   allm.append(min(ts))
  return min(allm),max(allm)
 lows=tuple(b[0] if i%n in A else b[1] for i,b in enumerate(bounds)); highs=tuple(b[1] if i%n in A else b[0] for i,b in enumerate(bounds)); l=score(lows);u=score(highs);s=[score(x) for x in it.product(*bounds)];vertices+=len(s)
 assert all(min(v[i] for v in s)==l[i] and max(v[i] for v in s)==u[i] for i in range(2))
print(json.dumps({'status':'PASS','finite_boxes':cases,'vertices':vertices,'exact_rational':True,'synthetic_only':True},indent=2))
