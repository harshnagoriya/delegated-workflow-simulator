"""Minimal hand-auditable event schedules; writes every observation, in delivery order."""
import csv
from pathlib import Path
from simulate import decide
root=Path(__file__).resolve().parent
def emit(name, parents, finish, open_at, close_at):
    events=[]
    for i,parent in enumerate(parents):
        born=0 if i==0 else finish[parent]
        assert open_at[i]>=born and close_at[i]>=finish[i]
        events.extend([(open_at[i],'open',i,parent,0),(close_at[i],'close',i,parent,parents.count(i))])
    events.sort()
    with (root/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['tick','kind','task','parent','sealed_child_count']);writer.writerows(events)
    return decide(events)
if __name__=='__main__':
    a=emit('balance_witness',[-1,0,0,1,1],[2,4,20,6,8],[0,2,2,4,4],[2,21,20,6,8])
    assert a['balance']==8 and a['joined']==21
    end=[1+10*i for i in range(12)]
    b=emit('quiet_witness',list(range(-1,11)),end,[0]+[v+125 for v in end[:-1]],[1]+[v+125 for v in end[1:]])
    assert b['quiet64']==65 and end[-1]==111 and b['joined']==236
    print(a,b)
