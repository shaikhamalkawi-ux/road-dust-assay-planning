"""Public synthetic verification; no empirical records."""
import sys
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
from unittest import TestCase, main
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from decision_extensions import (coverage_bounds, coverage_vectors, goal_analysis,
    pareto, membership, alpha_thresholds, mapping_frontiers, contrast_bounds,
    regret_cap, aggregate_count_bounds, next_ordinal)


class ExactDiagnostics(TestCase):
    def test_box_vertices(self):
        # Independent brute-force endpoint enumeration, including zero corners.
        boxes=[(0,0),(0,1),(1,2),(2,3)]
        for v in product(boxes,repeat=3):
            corners=[x for x in product(*v) if sum(x)>0]
            if not corners: continue
            for k in range(1,4):
                for a in combinations(range(3),k):
                    ratios=[F(sum(x[i] for i in a),sum(x)) for x in corners]
                    self.assertEqual(coverage_bounds(v,a),(min(ratios),max(ratios)))
        self.assertEqual(coverage_bounds([1,None],(0,)),(0,1))
        self.assertEqual(coverage_bounds([1,None],(1,)),(0,1))
        with self.assertRaises(ValueError): coverage_bounds([0,None],(0,))

    def test_vector_and_fuzzy(self):
        # Two-fraction synthetic target shares: balanced raw max-min differs
        # from heterogeneous requirements at a single-fraction budget.
        v=coverage_vectors([[6,4],[4,6]])
        self.assertEqual(goal_analysis(v,[F(3,5),F(2,5)])['full_minimum'],1)
        v=coverage_vectors([[55,35,10],[30,45,25]])
        r=goal_analysis(v,[F(1,2),F(3,10)])
        self.assertEqual((r['full_minimum'],r['restricted_minimum']),(1,2))
        tie={(0,):(F(1,2),F(1,2)),(1,):(F(1,2),F(1,2)),(2,):(F(1,4),F(1,4))}
        self.assertEqual(set(pareto(tie)),{(0,),(1,)})
        self.assertEqual(goal_analysis(tie,['1/2','1/2'])['raw_maxmin_winners'][1],((0,),(1,)))
        # Check direct alpha membership vs equivalent crisp feasibility.
        anchors=[('1/4','3/4'),('1/2','1')]
        for alpha in (F(0),F(1,4),F(1,2),F(1)):
            tau=alpha_thresholds(anchors,alpha)
            for x in product([F(i,8) for i in range(9)],repeat=2):
                self.assertEqual(min(membership(y,*ab) for y,ab in zip(x,anchors))>=alpha,
                                 all(y>=t for y,t in zip(x,tau)))
        with self.assertRaises(ValueError): alpha_thresholds([(0,0)],0)

    def test_frontier_preserves_threshold_feasibility(self):
        v=coverage_vectors([[2,3,5],[5,4,1],[1,2,7]],retained=[0])
        p=pareto(v)
        for tau in product(['1/4','1/2','3/4','1'],repeat=3):
            a,b=goal_analysis(v,tau),goal_analysis(p,tau)
            self.assertEqual(a['full_minimum'],b['full_minimum'])
            self.assertTrue(all(0 in s for s in a['frontier']))

    def test_revealed_map(self):
        maps={'A':coverage_vectors([[9,1]]),'B':coverage_vectors([[1,9]])}
        rows,env=mapping_frontiers(maps)
        self.assertEqual(rows[1]['resolution_interval'],(F(1,10),F(9,10)))
        self.assertEqual(rows[2]['fixed'],1)
        self.assertEqual(rows[1]['map_witnesses'],{'A':((0,),),'B':((1,),)})
        self.assertEqual(env[(0,)],(F(1,10),))
        with self.assertRaises(ValueError): mapping_frontiers({'A':maps['A'],'B':{(0,):(1,)}})

    def test_contrast(self):
        # Numerator and denominator relevance, and identical-plan cancellation.
        r=contrast_bounds([2,3,None,None],[-1,1,0,1])
        self.assertEqual((r['lower'],r['upper'],r['relevant']),(0,1,(2,3)))
        self.assertEqual(contrast_bounds([2,None,None],[0,0,0]),{'lower':0,'upper':0,'relevant':()})
        self.assertEqual(contrast_bounds([2,None],[1,1])['relevant'],())
        # Exact derivative relevance need not mean sensitivity at every completion.
        self.assertEqual(contrast_bounds([3,None,None],[0,0,1])['relevant'],(1,2))

    def test_cap(self):
        self.assertEqual(regret_cap([2,None],(0,),[1,1],0),{'state':'finite_cap','cap':2})
        self.assertEqual(regret_cap([2,None],(0,),[1,1],'1/2')['cap'],6)
        self.assertEqual(regret_cap([2,3],(0,),[1,1],0)['state'],'impossible_at_zero_cap')
        self.assertEqual(regret_cap([2,None],(0,),[1,1],0,[(0,)])['state'],'no_finite_restriction')

    def test_aggregate(self):
        self.assertEqual(aggregate_count_bounds(5,[('4/5','4/5')],'4/5'),(1,5))
        self.assertEqual(aggregate_count_bounds(5,[(0,0)],'4/5'),(0,0))
        self.assertEqual(aggregate_count_bounds(5,[(1,1)],'4/5'),(5,5))
        self.assertEqual(aggregate_count_bounds(5,[('4/5','4/5')]*2,'4/5'),(0,5))

    def test_continuation(self):
        self.assertEqual(next_ordinal([1,3,2],{1:[2,3]}),(2,F(5,6)))
        self.assertIsNone(next_ordinal([1,3,2],{1:[0,3]}))
        self.assertIsNone(next_ordinal([1],{0:[2]}))

if __name__=='__main__':main()
