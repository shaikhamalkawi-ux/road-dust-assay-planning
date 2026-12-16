# Map-envelope and fixed-cut certificates (S19–S20)

Open-source companion to *Decision-Specific Information Certificates for Road-Dust Chemical Assay Planning with Fuzzy Goals*. This source-code supplement is separate from the [browser application](https://shaikhamalkawi-ux.github.io/road-dust-assay-planning/), which retains the earlier planner and does not implement S19–S20.

## Run the public examples and tests

Python standard library only for the generic certificate and its tests (Python 3.13.5 was used for the archived numerical replay):

```sh
python run_example.py
python test_certificate.py
python empirical_replay_code/verify_corners.py
```

`certificate.py` implements shared-concentration map envelopes and fixed-cut classification for a fixed nonempty proper plan, strictly positive alternative mass maps, independent nonnegative concentration boxes with positive lower subtotal, and interior fuzzy ramps. Use rational strings or integers; `null` in the JSON input denotes an uncapped upper bound. The example and test fixtures are invented, not measurements. Score and class bounds are exact under the stated assumptions.

## Reproduce the empirical analyses with authorized inputs

`empirical_replay_code/` preserves the S19–S20 scripts and recorded environment. These require the frozen source-linked `input_ledger.csv`, original workbooks for source verification, and the S19 result files. They are not included in this public repository. See [Data access and source register](DATA_ACCESS.md) for public source links and the controlled access route. Do not substitute synthetic inputs for the empirical ledger.

After obtaining authorized inputs, follow the supplied confidential archive instructions. For the current scripts use the versions recorded in `empirical_replay_code/environment.json`; run `python run.py results`, `python threshold_audit.py threshold_results`, `python verify_source.py raw_workbooks` and `python verify_corners.py` from the replay directory. `figure.py` consumes the S19 summary. Empirical replay requires the exact source ledger and permissions, not merely these scripts.

No independent new specimens, laboratory assay or cost savings, or human validation are implied. The browser application remains the earlier release. The native Warsaw 2023 PAH workbook remains unavailable to this study and the original mass-map ambiguity is unresolved.

## Licensing

Project-owned code and tests: MIT (see the repository's LICENSE). Project-authored documentation and synthetic examples: CC BY 4.0. No grant is made for third-party data, restricted derivatives or publisher materials. See [LICENSE_SCOPE.md](LICENSE_SCOPE.md) and [SHA256SUMS.txt](SHA256SUMS.txt).
