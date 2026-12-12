"""Invented examples; no measured road dust records. Run from any directory."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from decision_extensions import *

v=coverage_vectors([[55,35,10],[30,45,25]])
tau=alpha_thresholds([('2/5','3/5'),('1/5','2/5')],'1/2')
r=goal_analysis(v,tau)
print('Synthetic targets:', tuple(map(str,tau)))
print('Full and restricted minimum:',r['full_minimum'],r['restricted_minimum'])
print('Exact feasible sets at full minimum:',r['full_pass'][r['full_minimum']])
print('Tied raw max-min winners:',r['raw_maxmin_winners'][r['full_minimum']])
print('Pareto labels:', sorted(r['frontier']))
rows,_=mapping_frontiers({'A':coverage_vectors([[9,1]]),'B':coverage_vectors([[1,9]])})
print('One-fraction fixed vs revealed map:',str(rows[1]['fixed']),str(rows[1]['revealed']))
print('Missing record contrast:',contrast_bounds([2,3,None,None],[-1,1,0,1]))
print('Hypothetical common concentration cap:',regret_cap([2,None],(0,),[1,1],'1/2'))
print('Possible joint count from invented means:',aggregate_count_bounds(5,[('4/5','4/5')]*2,'4/5'))
print('Information-restricted next choice:',next_ordinal([1,3,2],{1:[2,3]}))
