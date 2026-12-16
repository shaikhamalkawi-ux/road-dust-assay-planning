"""Run the invented, non-empirical teaching example."""
from pathlib import Path
import json
from certificate import evaluate
args = json.loads(Path(__file__).with_name("synthetic_example.json").read_text())
result = evaluate(**args)
assert result["class_bounds"] == (1, 1)
print(json.dumps(result, default=str, indent=2))
