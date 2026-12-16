"""Deterministic synthetic tests, no measured or source-linked records."""
from certificate import evaluate
from fractions import Fraction as F
from itertools import product
import random,json
rng=random.Random(35124)
cases=vertices=0
for _ in range(100):
    n=3; nt=2
    maps=[[rng.randint(1,9) for j in range(n)] for m in range(3)]
    plan={0,2}
    boxes=[[(rng.randint(1,6),rng.randint(7,12)) for j in range(n)] for t in range(nt)]
    ramps=[(F(rng.randint(1,4),10),F(rng.randint(6,9),10)) for t in range(nt)]
    def score(c):
        scores=[]
        for w in maps:
            ts=[]
            for t,row in enumerate(c):
                q=[w[j]*row[j] for j in range(n)]
                u=F(sum(q[j] for j in plan),sum(q))
                a,b=ramps[t];ts.append(max(F(0),min(F(1),(u-a)/(b-a))))
            scores.append(min(ts))
        return min(scores),max(scores)
    scores=[score([v[:n],v[n:]]) for v in product(*(x for row in boxes for x in row))]
    vertices+=len(scores)
    for alpha in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
        e=evaluate(maps,plan,boxes,ramps,alpha)
        assert e["guaranteed"]==(min(v[0] for v in scores),max(v[0] for v in scores))
        assert e["possible"]==(min(v[1] for v in scores),max(v[1] for v in scores))
        labels=[int(g>=alpha)+int(h>=alpha) for g,h in scores]
        assert e["class_bounds"]==(min(labels),max(labels))
        cases+=1
# unbounded selected/omitted and inclusive equality, using invented data.
assert evaluate([[1,1]],{0},[[(1,1),(0,None)]],[(F(1,4),F(3,4))],F(1,2))["class_bounds"]==(0,2)
assert evaluate([[1,1]],{0},[[(0,None),(1,1)]],[(F(1,4),F(3,4))],F(1))["class_bounds"]==(0,2)
assert evaluate([[1,1],[3,1]],{0},[[(1,1),(1,1)]],[(F(1,4),F(3,4))],F(1,2))["class_bounds"]==(2,2)
assert evaluate([[1,3],[3,1]],{0},[[(1,1),(1,1)]],[(F(1,4),F(3,4))],F(1,2))["class_bounds"]==(1,1)
print(json.dumps({"status":"PASS","synthetic_finite_boxes":100,"finite_vertices":vertices,"cut_checks":cases,"boundary_cases":4},indent=2))
