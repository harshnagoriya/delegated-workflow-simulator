"""Analyze trace records, preserving seed blocks in paired uncertainty estimates."""
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path
from random import Random
from simulate import RULES

root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'traces.csv').open()))
def select(**filters):
    return [r for r in rows if all(r[k]==str(v) for k,v in filters.items())]

def median(v):
    return statistics.median(v) if v else None

def metrics(rs,key):
    early=absent=unsupported=0
    delays=[]
    for r in rs:
        if r[key]=='':
            absent+=1
            continue
        tick=int(r[key])
        delta=tick-int(r['truth'])
        early+=delta<0
        unsupported+=r['last_close']=='' or tick<int(r['last_close'])
        if delta>=0:
            delays.append(delta)
    return dict(n=len(rs),early=early,absent=absent,unsupported=unsupported,delay=median(delays))

def ci(rs,a,b):
    by_seed=defaultdict(list)
    for r in rs:
        early=lambda k: bool(r[k]) and int(r[k])<int(r['truth'])
        by_seed[r['seed']].append(int(early(a))-int(early(b)))
    diff=[statistics.mean(v)*100 for v in by_seed.values()]
    rng=Random(4491)
    boot=sorted(statistics.mean(rng.choices(diff,k=len(diff))) for _ in range(10000))
    return [statistics.mean(diff),boot[249],boot[9749]]

clean=select(jitter=48,loss=0,repeat=0)
main={k:metrics(clean,k) for k in RULES}
sensitivity={str(j):{k:metrics(select(loss=0,repeat=0,jitter=j),k) for k in RULES} for j in [0,12,48]}
shape={s:{k:metrics([r for r in clean if r['shape']==s],k) for k in ('visible','balance','joined')} for s in ['chain','star','binary','recursive']}
loss={}
for size in [15,63,255]:
    for rep in [0,1]:
        rs=select(size=size,loss=.03,repeat=rep,jitter=48)
        loss[f'{size}/{rep}']={'cert':metrics(rs,'joined'),'packets':statistics.mean(int(r['deliveries']) for r in rs)}
stats={'rows':len(rows),'decisions':len(rows)*len(RULES),'clean':main,'sensitivity':sensitivity,'shape':shape,'loss':loss,
       'paired':ci(clean,'balance','prefix'),'visible_quiet':ci(clean,'visible','quiet16'),
       'total_events':sum(int(r['deliveries']) for r in rows),'joined_early':metrics(rows,'joined')['early']}
(root/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')
print('Main comparison',main)
print('by shape',[(s,shape[s]['balance']['early']) for s in shape])
print('loss',loss)
print('paired',stats['paired'],stats['visible_quiet'])
