import json,sys
from pathlib import Path
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p/'src'))
from plan_fraction_panel import plan
d=json.loads((p/'examples/synthetic_input.json').read_text()); expected=json.loads((p/'examples/synthetic_output.json').read_text())
assert plan(d)==expected
d.pop('reference_contributions');r=plan(d);assert r['reference_oracle']['point_count'] is None
assert all(v['stress_diagnosis']=='reference_not_evaluable' for v in r['rules'].values())
print('PASS: synthetic reference and no-reference abstention')
d=json.loads((p/'examples/ordering_input.json').read_text());assert plan(d)==json.loads((p/'examples/ordering_output.json').read_text());print('PASS: ordering illustration')
from repair_plan import repair
d=json.loads((p/'examples/repair_input.json').read_text());assert repair(d)==json.loads((p/'examples/repair_output.json').read_text());print('PASS: synthetic repair example')
