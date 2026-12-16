# Road Dust Assay Planner

Research software companion for **Decision-Specific Information Certificates for Road-Dust Chemical Assay Planning with Fuzzy Goals** (Algorithms submission-stage manuscript; not a claim of publication or acceptance).

## Use the application — ALG3-P2

- [Open the unified browser application](https://shaikhamalkawi-ux.github.io/road-dust-assay-planning/) (requires GitHub Pages deployment).
- [Standalone HTML](docs/index.html): download the raw HTML and open it in a current desktop browser. The four certificate modes and original multi-target planner are included in one file.
- [User guide](unified/README.md), [blank Excel workbook](unified/examples/Assay_Planner_Blank.xlsx), [completed synthetic workbook](unified/examples/Assay_Planner_Examples.xlsx), [CSV examples](unified/examples/).

Choose Compare Two Plans, Check Chemical Coverage, Estimate Required Fractions or Evaluate Multiple Chemical Goals. The original mass/size/auxiliary ranking and shared multi-target planner is available under Advanced Planning and as [legacy HTML](docs/legacy.html). The new modes support manual, Excel or CSV input, current evidence vs retrospective certificates, result CSV and browser PDF printing. Legacy inputs remain JSON. Examples are synthetic. The exact core is local-only; no network or Python is required for browser calculations. See the guide for compatibility and scope.

## Software and tests

- Original exact planner: `src/plan_fraction_panel.py`, `src/planner_core.js`, `src/repair_plan.py`, `src/planner_ui.js`, `src/template.html`, `src/build_app.py` (legacy HTML rebuild).
- [Extended mathematical diagnostics](docs/decision_extensions.md): target-specific Pareto and fuzzy-cut analysis, fixed/revealed mapping, missing-record relevance, hypothetical regret caps, aggregate count bounds and information-restricted continuation.
- Unified source and synthetic fixtures: `unified/src/`, `unified/examples/`, `unified/tests/`. The standalone build does not require third-party packages.

```sh
python unified/build_standalone.py
node unified/tests/test_budget.js unified/tests/test_cases.json.gz
node unified/tests/test_fuzzy_and_legacy.js
python tests/test_planner.py
node tests/test_planner.js
python tests/test_decision_extensions.py
```

To rebuild the unified Pages entry, copy `unified/Road_Dust_Assay_Planner.html` to `docs/index.html` after the standalone build. `python src/build_app.py` rebuilds the legacy entry only. The original public HTML is retained exactly in the unified source and `docs/legacy.html` at release.

## Scope and evidence

Coverage refers to compatible additive chemical contributions within a declared fraction menu, not whole-sample recovery, risk or removal. Unknown values are not zero. Independent intervals, compatible units and a positive known subtotal are required in certificate modes. Fuzzy satisfaction is a declared goal score, not a probability or safety measure. Reference minima use hidden reference values retrospectively, not prospective query guarantees or measured laboratory savings. The public files do not reproduce every empirical result: original source materials and private source-linked replays are excluded pending source permissions. The manuscript and supplementary materials document source locators and conditions.

## Licenses

Project-owned software: [MIT](LICENSE). Original templates, synthetic examples and documentation: CC BY 4.0. See [scope and attribution](LICENSE_SCOPE.md) for the material-specific treatment. No third-party data license is asserted.

## Map-envelope and fixed-cut certificates (S19–S20)

The [new Python source-code supplement](fixed-cut-certificates/) provides exact generic certificates, a synthetic JSON example, tests, and the S19–S20 empirical replay scripts (authorized inputs required). See the [data-access and source register](fixed-cut-certificates/DATA_ACCESS.md) for public source catalogues and controlled empirical access. The browser application remains the earlier release; no restricted empirical materials are included.
