from pathlib import Path
import csv,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
rows=list(csv.DictReader((P/'diagnostics.csv').open()))
fig,ax=plt.subplots(figsize=(6.25,2.6),layout='constrained')
shapes=['chain','star','binary','recursive']
for k,offset,color,lab in [('visible',-.18,'#346780','Visible set empty'),('balance',.18,'#a85228','Unordered balance')]:
    data=[next(r for r in rows if r['stratum']=='shape' and r['value']==s and r['policy']==k) for s in shapes]
    x=[i+offset for i in range(4)]
    bars=ax.bar(x,[int(r['early']) for r in data],width=.32,color=color,label=lab)
    ax.bar_label(bars,padding=2,fontsize=8)
ax.set(ylabel='Physically early decisions',xticks=range(4),xticklabels=['Chain','Star','Binary','Recursive'],ylim=(0,430))
ax.legend(loc='upper right',frameon=False,fontsize=8)
ax.spines[['right','top']].set_visible(False)
fig.savefig(P/'topology.png',dpi=600)
