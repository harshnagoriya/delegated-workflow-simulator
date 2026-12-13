"""Enumerate arrival orders on small trees; check an explicit dispatch/work trace."""
from collections import Counter
from itertools import permutations, product
from simulate import decide

def small():
    print("size,trees,orders,orders_with_premature_balance_evidence")
    for n in range(1,7):
        trees=orders=bad=0
        for choices in product(*(range(i) for i in range(1,n))):
            parents=(-1, *choices)
            degree=Counter(choices)
            trees+=1
            for order in permutations(range(n)):
                arrivals=[(t,'close',i,parents[i],degree[i]) for t,i in enumerate(order)]
                stops=decide(arrivals)
                assert stops['joined']==stops['prefix']==n-1
                bad+=stops['balance']<n-1
                orders+=1
        print(n,trees,orders,bad,sep=',')

def witness():
    # Root closes at 2, A at 4, C at 6, D at 8, B at 20.
    # A's record is delayed to tick 21 even though its children finish.
    parents=(-1,0,0,1,1)
    degree=(2,2,0,0,0)
    ends=(2,4,20,6,8)
    arrivals=(2,21,20,6,8)
    events=[(0 if i==0 else ends[parent],'open',i,parent,0) for i,parent in enumerate(parents)]
    events += [(arrivals[i],'close',i,parent,degree[i]) for i,parent in enumerate(parents)]
    result=decide(sorted(events))
    assert result['balance']==8 and result['prefix']==result['joined']==21 and max(ends)==20
    return result

if __name__=='__main__':
    witness()
    small()
