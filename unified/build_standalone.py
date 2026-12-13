from pathlib import Path
import base64,json
p=Path(__file__).resolve().parent;s=p/'src';e=p/'examples'
assets={k:base64.b64encode(v.read_bytes()).decode() for k,v in [('legacy',s/'legacy_public.html'),('blank',e/'Assay_Planner_Blank.xlsx'),('example',e/'Assay_Planner_Examples.xlsx')]}
x=(s/'shell.html').read_text().replace('<!-- CORE_SCRIPTS -->','\n'.join('<script>'+ (s/f).read_text()+'</script>' for f in ['core.js','fuzzy.js','xlsx_import.js'])).replace('/* ASSETS */',json.dumps(assets,separators=(',',':'))).replace('/* UNIFIED_UI */',(s/'unified_ui.js').read_text())
(p/'Road_Dust_Assay_Planner.html').write_text(x)
