"""Rebuild the manuscript figure (optional dependency: matplotlib)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
s=json.loads((p/'summary.json').read_text())['loss']
xs=[15,63,255]
fig,ax=plt.subplots(figsize=(6.2,2.65),layout='constrained')
for rep,marker,color,lab in [(0,'o','#1e4771','One transmission'),(1,'s','#a14627','Two transmissions')]:
    obs=[100*(1-s[f'{n}/{rep}']['cert']['absent']/512) for n in xs]
    ax.plot(xs,obs,linestyle='none',marker=marker,ms=7,color=color,label=lab+' (observed)')
    ns=range(15,256)
    ax.plot(ns,[100*(1-.03**(1+rep))**n for n in ns],color=color,lw=1.4,ls='--' if rep else '-',label=lab+' (model)')
ax.set(xlabel='Tasks in delegation tree',ylabel='Workflows certified (%)', xticks=xs,ylim=(-4,105),yticks=[0,25,50,75,100])
ax.spines[['top','right']].set_visible(False)
ax.grid(axis='y',alpha=.22)
ax.legend(fontsize=8,loc='center right',frameon=True)
fig.savefig(p/'coverage.png',dpi=600)
