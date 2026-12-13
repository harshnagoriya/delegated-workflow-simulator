"""Sensitivity to dependence between two transmissions of the same terminal report."""
from itertools import product
from pathlib import Path
import csv, random
from simulate import SHAPES, workload, channel_draws, observe, decide
P=Path(__file__).resolve().parent
def run():
    with (P/'dependence.csv').open('w',newline='') as out:
        w=csv.writer(out);w.writerow(['shape','size','seed','workers','rho','missing','certified','delay','deliveries'])
        for shape,size,seed in product(SHAPES,(15,63,255),range(64)):
            base=channel_draws(shape,size,seed)
            flags=random.Random(13599837+100000*size+100*seed+SHAPES.index(shape))
            switches=[flags.random() for _ in range(size)]
            for workers in (4,16):
                work=workload(shape,size,seed,workers)
                for rho in (0,.25,.5,1):
                    draws=[(*v[:6],v[2] if u<rho else v[6]) for u,v in zip(switches,base)]
                    events=observe(work,draws,48,.03,1)
                    result=decide(events)
                    first={}
                    for t,k,i,_,_ in events:
                        if k=='close': first.setdefault(i,t)
                    cert=len(first)==size
                    assert result['prefix']==result['joined']==(max(first.values()) if cert else None)
                    w.writerow([shape,size,seed,workers,rho,size-len(first),int(cert),result['joined']-max(work[2]) if cert else '',len(events)])
if __name__=='__main__':run()
