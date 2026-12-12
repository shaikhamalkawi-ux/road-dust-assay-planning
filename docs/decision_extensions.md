# Exact decision diagnostics: public software companion

The portable standard-library module [`decision_extensions.py`](../src/decision_extensions.py) implements the finite-menu mathematical diagnostics described in *Chemical Assay Planning for Road Dust: Minimum Fraction Counts under Incomplete Information*. These routines complement, rather than replace, the existing Python and browser planners and reference repair executable. They are generic implementations; they are not the original private, dataset-specific research replay scripts. No new scientific result or operational validation is claimed.

## Run the synthetic examples and checks

```sh
python examples/decision_extensions_demo.py
python tests/test_decision_extensions.py
```

All supplied example values are invented; none is a recovered experimental record. The module uses `fractions.Fraction`. Target shares and memberships are on [0,1], not percentage points; selection indices are zero-based, in ascending size order. Supply compatible additive contributions (mass times concentration, or a directly reported compatible load). Do not multiply an already mass-weighted load by mass again. A scalar contribution is exact; a pair `(lo, hi)` defines a nonnegative independent interval; `None` denotes an independently uncapped missing contribution, not a zero. The bound routine excludes zero-total states and requires a positive possible known subtotal. No chemistry or no valid reference: abstain. The enumeration utility is restricted to 12 fractions; no scalability claim is made.

| Method | Public function or existing module | Interpretation |
|---|---|---|
| Point and bounded fraction count, ordering and common-set overhead | `plan_fraction_panel.py`, browser planner | Exact reference enumeration, conservative lower/upper count tests |
| Retaining completed fractions | `repair_plan.py` | Reference-only containing-set repair and commitment overhead |
| Marginal coverage bounds | `coverage_bounds`, `coverage_vectors` | Lower certificates; upper tests necessary, not jointly sufficient in general |
| Unequal targets and Pareto labels | `pareto`, `goal_analysis` | Same-count nondominance, all equal-vector labels retained, full vector search versus all tied common raw max-min winners |
| Fuzzy aspirations | `membership`, `alpha_thresholds` | Clipped linear ramps; positive alpha cut gives equivalent target-specific threshold; zero cut admits all |
| Fixed vs revealed mapping | `mapping_frontiers` | Finite-map lower-bound frontiers and fixed-envelope vectors, using the same candidate family and target order |
| Missing-record relevance | `contrast_bounds` | Sharp closure of a fixed-set contrast at fixed known values, with independently unbounded missing contributions |
| Hypothetical cap | `regret_cap` | Inventory-normalized loss against allowed same-count challengers, on a declared independent box |
| Aggregate mean information | `aggregate_count_bounds` | Possible joint historical count under matched equally weighted observations and unrestricted cross-target dependence |
| Information-restricted continuation | `next_ordinal` | Exploratory ordinal-nearest rule, uses only masses and already revealed concentrations |

### Mathematical interpretation

For a supplied vector of lower coverages `v(A)`, retain candidates of the same cardinality that are not strictly componentwise dominated. Distinct selections with equal maximal vectors are retained. A heterogeneous requirement is feasible if any admissible vector meets every component. The deliberately restricted comparator retains **all** tied maximizers of the smallest raw coverage at each count; it can discard a feasible heterogeneous alternative. It is not the full original method, and restricted feasible counts need not be monotone in an arbitrary supplied family. Apply retained-set constraints before pruning. For anchors `a < b`, the clipped ramp is `max(0,min(1,(v-a)/(b-a)))`; a positive cut `alpha` is exactly the crisp threshold `a+alpha*(b-a)`. At zero the threshold is zero. Membership is not a probability, confidence level or newly measured preference.

The fixed-map envelope uses the componentwise minimum across the allowed maps for each unchanged selection. The fixed frontier is max over selections of the minimum lower coverage across maps and targets. The revealed frontier is min over maps of the best lower coverage under that map. The open-left, closed-right interval `(fixed,revealed]` describes requirements whose **lower-bound certificate** changes after correct revelation. Equivalence to actual robust sufficiency requires exact marginal lower endpoints. The map family is not a probability distribution. The comparison assumes reference chemistry and correct mapping revelation before selecting.

For a fixed pair of selections, let `d` be the proxy indicator minus baseline indicator, `T` the positive known subtotal and `N` its contrast numerator. With independently nonnegative uncapped missing values, the sharp closure endpoints are min and max of `N/T` and the missing coefficients. A missing coordinate is structurally irrelevant exactly when `N=d_i*T` and every other missing coefficient equals `d_i`. Relevance is uniform over completions; it is not a minimum retrieval claim for a particular realized completion. The cap diagnostic uses the same declared domain with a hypothetical common missing concentration cap, not a cap estimated from historical observations. Aggregate mean bounds concern possible historical counts, not reconstructed samples or future success probabilities. The ordinal rule is an exploratory comparator, not a calibrated predictor or stopping rule.

## Evidence and publication boundary

The public release includes only portable project code, synthetic examples, tests and method documentation. No private source workbooks, individual empirical rows, unpublished derived tables/figures, private review correspondence, or full manuscript packages are included. The empirical data-coupled runners and source ledgers remain in the controlled research archive; the public package cannot reproduce the whole paper without permitted reference inputs. The earlier randomized/adaptive empirical solver and compound-mixture coefficient audit are not implemented in this portable extension. No public software license or DOI is asserted here; the repository's existing licensing status is unchanged. Standard mathematical operations have established foundations, including Bellman and Zadeh (1970), DOI 10.1287/mnsc.17.4.B141, Manski (2005), DOI 10.1016/j.ijar.2004.10.006, and Ben-Tal et al. (2004), DOI 10.1007/s10107-003-0454-y. This implementation does not claim invention of Pareto pruning or fuzzy cuts.
