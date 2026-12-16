"""Verify cached workbook cells against the frozen historical concentration ledger."""
import openpyxl,csv,collections,re,hashlib,json,sys
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parent; base=Path(sys.argv[1]); records={};hashes={}
for fn,header,labels in [('02 - PAEs Warsaw 2024.xlsx',2,{'DBP','DEHP'}),('03 - BPA Warsaw 2024.xlsx',3,{'BPA'})]:
 p=base/fn;hashes[fn]=hashlib.sha256(p.read_bytes()).hexdigest();s=openpyxl.load_workbook(p,read_only=True,data_only=True).active;rows=list(s.values)
 for r in rows:
  targets=labels.intersection(str(v) for v in r[:6]);
  if not targets:continue
  t=next(iter(targets))
  for j,h in enumerate(rows[header-1]):
   m=re.fullmatch(r'WAW([1-4]) (<0\.2|0\.2|0\.4|0\.6|0\.8)',str(h))
   if m:records[m[1],t,m[2]]=F(str(r[j]))
ledger=collections.defaultdict(set)
for r in csv.DictReader((P/'input_ledger.csv').open()):
 if r['domain']=='Warsaw2024':ledger[r['parent'],r['target'],r['bin']].add(F(r['q'])/F(r['mass']))
assert len(records)==len(ledger)==60 and set(records)==set(ledger) and all(len(v)==1 for v in ledger.values())
err=[abs(v-next(iter(ledger[k]))) for k,v in records.items()];assert max(err)<F(1,10**12)
q={'n':len(records),'exact_decimal_matches':sum(d==0 for d in err),'max_absolute_difference_mg_per_kg':float(max(err)),'all_agree_within_1e_12_mg_per_kg':True,'hashes':hashes,'scope':'Workbook cached numeric concentrations; not new independent sample or mass-map resolution.'}
print(json.dumps(q,indent=2))
