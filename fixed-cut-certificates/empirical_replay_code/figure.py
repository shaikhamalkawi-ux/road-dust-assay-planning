"""Render the S19 comparison figure from the archived exact replay summary."""
import csv,sys
from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
r=next(x for x in csv.DictReader((P/'results/summary.csv').open()) if x['parent']=='all' and x['stratum']=='nondegenerate')
n=int(r['n']); two=int(r['panel_worst_less_than3']); assert int(r['panel_envelope_less_than3'])==0
v=[float(r['minimum_worst_mean']),float(r['minimum_envelope_mean'])]
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','pdf.fonttype':42})
fig,axs=plt.subplots(1,2,figsize=(7.2,2.65),gridspec_kw={'width_ratios':[1.0,1.35]},layout='constrained')
a=axs[0];a.barh([1,0],v,color=['#247b83','#b97937'],height=.55);a.set_yticks([1,0],['Guaranteed score','Full envelope']);a.set_xlim(0,9.7);a.set_xticks([0,3,6,9]);a.set_xlabel('Minimum individual records');a.axvline(9,c='#555555',ls=':',lw=1);a.set_title('(a) Mean record count',loc='left',fontsize=10)
for i,x in zip([1,0],v):a.text(x+.12,i,f'{x:.2f}',va='center',fontsize=10)
a=axs[1];a.barh(1,two,color='#247b83',height=.55,label='Two panels');a.barh(1,n-two,left=two,color='#b97937',height=.55,label='Three panels');a.barh(0,n,color='#b97937',height=.55);a.set_xlim(0,1000);a.set_yticks([1,0],['Guaranteed score','Full envelope']);a.set_xlabel(f'Masked decisions (of {n})');a.set_title('(b) Minimum whole-bin panels',loc='left',fontsize=10);a.text(two/2,1,str(two),ha='center',va='center',color='white',weight='bold');a.text(two+(n-two)/2,1,str(n-two),ha='center',va='center',color='white',weight='bold');a.text(n/2,0,str(n),ha='center',va='center',color='white',weight='bold');a.legend(loc='upper center',bbox_to_anchor=(.5,-.27),ncol=2,frameon=False,fontsize=8)
for a in axs:
 for sp in ('top','right'):a.spines[sp].set_visible(False)
fig.savefig(sys.argv[1] if len(sys.argv)>1 else str(P/'FigS5_MapEnvelope.pdf'),bbox_inches='tight');plt.close(fig)
