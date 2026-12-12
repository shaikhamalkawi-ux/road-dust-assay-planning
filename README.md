# Road-dust chemical assay planning

Research companion for **Chemical Assay Planning for Road Dust: Minimum Fraction Counts under Incomplete Information**.

**[Open the interactive planning aid (GitHub Pages)](https://shaikhamalkawi-ux.github.io/road-dust-assay-planning/)** — Pages must be enabled by the repository administrator. The self-contained [HTML application](docs/index.html) can also be downloaded and opened locally without a server or account.

## Quick start

1. Select **Load synthetic example**.
2. Read and tick the reference-conditions acknowledgement (the example is synthetic).
3. Select **Evaluate plan**; inspect the target-specific capture, necessary and sufficient reference counts, and capacity/ordering diagnosis.
4. Change the budget or threshold, or switch to no reference chemistry. The tool must abstain from coverage/count claims when reference chemistry is unavailable. Save the JSON result for traceability.

Both four-bin examples are deliberately invented, with two chemical targets, 80% requirements and budget 2. **Load synthetic example** illustrates an insufficient budget (reference minimum: four). **Load ordering example** illustrates an ordering limitation (reference minimum: two; mass-ranked selection fails, the invented auxiliary score succeeds). Neither is an experimental sample or evidence of magnetic superiority.

## Code and reproduction

- `src/plan_fraction_panel.py`: original exact Python planner (standard library).
- `src/planner_core.js`: unchanged exact-rational browser engine.
- `src/repair_plan.py`: reference-only commitment-repair executable; its output is not a prospective recommendation.
- `src/planner_ui.js`, `src/template.html`, `src/build_app.py`: offline browser interface and rebuild. Public presentation changes only.
- `examples/`: synthetic inputs and Python reference results.
- `tests/`: small public synthetic smoke checks. These do not reproduce the full private research archive.

Run from the repository root:

```sh
python src/plan_fraction_panel.py examples/synthetic_input.json
python tests/test_planner.py
node tests/test_planner.js
python src/build_app.py
```

## Extended exact decision diagnostics

See [method documentation](docs/decision_extensions.md) for the portable target-specific Pareto and fuzzy-cut analysis, fixed/revealed mapping certificates, missing-record relevance, hypothetical regret caps, aggregate count bounds and information-restricted continuation. These additional Python routines preserve exact rational arithmetic and use synthetic examples only; the existing browser interface is unchanged.

```sh
python examples/decision_extensions_demo.py
python tests/test_decision_extensions.py
```

## Scientific scope and evidence boundaries

The decision unit is a disjoint physical size fraction, ordered finest to coarsest. The endpoint is the normalized calculated chemical contribution within a declared, compatible reference menu; it is not the independently measured total inventory. The tool compares mass, finest-first and optional auxiliary rankings and enumerates reference subsets. It reports exact point and declared-box bounds. The upper count refers to a fixed sufficient reference subset, and the lower count is optimistic, not a joint attainability guarantee. Input identities, units, reference domains and uncertainty assumptions require external verification. The application is a retrospective protocol-design aid, not a validated stopping rule, prediction of future coverage, environmental risk assessment or certificate of monetary savings. Counts are physical fractions, not actual assay costs.

## Data and release scope

Only project software, synthetic teaching fixtures and their tests are included here. Private Warsaw/Vienna source data, restricted workbooks and historical archives are not published. Full manuscript-specific empirical reproduction requires the source records and permissions described in the manuscript; this public repository alone does not reproduce all published numbers. Source citations remain in the manuscript and supplement. No third-party redistribution rights are asserted. The public repository is accessible for inspection and demonstration; the formal software license and archival release identifier remain subject to author confirmation.

Repository: https://github.com/shaikhamalkawi-ux/road-dust-assay-planning
