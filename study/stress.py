"""Post hoc sensitivity to a longer delay bound, with the primary workload unchanged."""
import csv
from itertools import product
from pathlib import Path
from simulate import SHAPES, RULES, workload, channel_draws, observe, decide
p=Path(__file__).resolve().parent/'stress.csv'
with p.open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['shape','size','seed','workers','jitter','truth',*RULES])
    for shape,size,seed,workers in product(SHAPES,(15,63,255),range(64),(4,16)):
        work=workload(shape,size,seed,workers)
        events=observe(work,channel_draws(shape,size,seed),192,0,False)
        out=decide(events)
        first={}
        for tick,kind,node,_,_ in events:
            if kind=='close':
                first.setdefault(node,tick)
        assert out['joined']==out['prefix']==max(first.values())
        w.writerow([shape,size,seed,workers,192,max(work[2]),*out.values()])
