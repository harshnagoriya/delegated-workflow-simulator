"""Controlled single-process asyncio workers. Events rather than sleeps set the test order."""
import asyncio
import csv
from collections import Counter
from pathlib import Path
from simulate import decide
P=Path(__file__).resolve().parent
MODES=('in_order','hold_parent','lose_parent','redeliver_parent')
CHILDREN={0:(1,2),1:(3,4),2:(),3:(),4:()}
async def trial(mode, run):
    tasks={}
    records=[]
    timeline=[]
    completed=asyncio.Queue()
    gates=[asyncio.Event() for _ in CHILDREN]
    close_seen={}
    stop={}
    def deliver(kind,node,parent,degree):
        tick=len(records)
        records.append((tick,kind,node,parent,degree))
        if kind=='close':
            close_seen.setdefault(node,(parent,degree))
        # A second implementation from set relations, evaluated at every delivery.
        # A full certificate requires every known record to be connected under the root.
        child_counts=Counter(p for p,k in close_seen.values())
        pending=[i for i,t in tasks.items() if not t.done()]
        is_active=bool(pending)
        timeline.append([run,mode,tick,kind,node,parent,degree,' '.join(map(str,sorted(pending)))])
        if 0 not in close_seen:return
        bal=1+sum(k-1 for _,k in close_seen.values())
        if bal==0:stop.setdefault('balance',(tick,is_active))
        # All observed nodes have unique, truthful parents in this tree.
        full=all(child_counts[i]==k for i,(_,k) in close_seen.items())
        if full:stop.setdefault('join',(tick,is_active))
    async with asyncio.TaskGroup() as group:
        def launch(node,parent):
            async def worker():
                await gates[node].wait()
                for child in CHILDREN[node]:launch(child,node)
                return node,parent,len(CHILDREN[node])
            task=group.create_task(worker())
            tasks[node]=task
            deliver('open',node,parent,0)
            task.add_done_callback(lambda t: completed.put_nowait(t.result()))
        launch(0,-1)
        saved=None
        for expected in (0,1,3,4,2):
            gates[expected].set()
            node,parent,count=await completed.get()
            assert node==expected and tasks[node].done()
            if node==1 and mode!='in_order':
                saved=(node,parent,count)
            else:
                deliver('close',node,parent,count)
            if node==4 and mode=='hold_parent':deliver('close',*saved)
            if node==2 and mode=='redeliver_parent':deliver('close',*saved)
    assert all(t.done() for t in tasks.values()) and len(tasks)==5
    offline=decide(records)
    for key,impl in [('join','joined'),('balance','balance')]:
        assert (stop[key][0] if key in stop else None)==offline[impl]
    assert offline['joined']==offline['prefix']
    assert stop['balance'][1]==(mode!='in_order')
    assert ('join' in stop)==(mode!='lose_parent')
    assert not stop.get('join',(None,False))[1]
    return timeline
async def main():
    with (P/'runtime_events.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['run','mode','event','kind','id','parent','degree','unfinished_registered_tasks'])
        for mode in MODES:
            for run in range(20):w.writerows(await trial(mode,run))
if __name__=='__main__':asyncio.run(main())
