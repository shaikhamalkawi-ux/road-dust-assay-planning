from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'template.html').read_text().replace('/* CORE */',(p/'planner_core.js').read_text()).replace('/* UI */',(p/'planner_ui.js').read_text())
(p.parent/'docs'/'legacy.html').write_text(s)
