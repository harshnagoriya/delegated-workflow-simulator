"""Offline, matched-trace simulation of termination reports. Python 3.10+, standard library."""
import argparse
import csv
import heapq
import itertools
import random
from collections import Counter, defaultdict
from pathlib import Path

SHAPES = ("chain", "star", "binary", "recursive")
RULES = ("root", "visible", "quiet4", "quiet16", "quiet64", "balance", "prefix", "joined")


def workload(shape, size, seed, workers):
    rng = random.Random(100000 * size + 100 * seed + SHAPES.index(shape))
    parents = [-1]
    for node in range(1, size):
        parent = {"chain": node-1, "star": 0, "binary": (node-1)//2}.get(shape)
        parents.append(rng.randrange(node) if parent is None else parent)
    children = [[] for _ in parents]
    for node in range(1, size):
        children[parents[node]].append(node)
    effort = [rng.randint(1, 12) for _ in parents]
    dispatch = [rng.randint(1, 5) for _ in parents]
    available = [0] * workers
    pending = [(0, 0)]
    end = [0] * size
    while pending:
        ready, node = heapq.heappop(pending)
        start = max(ready, heapq.heappop(available))
        end[node] = start + effort[node]
        heapq.heappush(available, end[node])
        for child in children[node]:
            heapq.heappush(pending, (end[node] + dispatch[child], child))
    return parents, list(map(len, children)), end


def channel_draws(shape, size, seed):
    rng = random.Random(7890123 + size*100000 + seed*100 + SHAPES.index(shape))
    return [tuple(rng.random() for _ in range(7)) for _ in range(size)]


def observe(work, draws, jitter, loss, repeat):
    parents, degree, end = work
    events = []
    for node, (op, first, lost, duplicate, gap, again, lost_again) in enumerate(draws):
        created = 0 if node == 0 else end[parents[node]]
        events.append((created + int(op*(jitter+1)), 'open', node, parents[node], 0))
        at = end[node] + int(first*(jitter+1))
        record = ('close', node, parents[node], degree[node])
        if lost >= loss:
            events.append((at, *record))
            if duplicate < .20:
                events.append((at+1+int(8*gap), *record))
        if repeat and lost_again >= loss:
            events.append((end[node]+64+int(again*(jitter+1)), *record))
    return sorted(events)


def decide(events):
    """Only arrival ticks and delivered payloads are visible here; no size or true end."""
    stops = {key: None for key in RULES}
    open_ids = {0}
    closed = {}
    child_joins = Counter()
    joined = set()
    reachable = set()
    held_children = defaultdict(list)
    frontier = 1
    balance = 1
    quiet_since = None
    def fire_quiet(tick):
        if quiet_since is not None:
            for wait in (4, 16, 64):
                key = f"quiet{wait}"
                if stops[key] is None and quiet_since+wait <= tick:
                    stops[key] = quiet_since+wait
    for tick, batch in itertools.groupby(events, key=lambda e: e[0]):
        fire_quiet(tick-1)
        changed = False
        for _, kind, node, parent, degree in batch:
            if kind == 'open':
                if node not in open_ids and node not in closed:
                    open_ids.add(node)
                    changed = True
            elif node not in closed:
                changed = True
                closed[node] = (parent, degree)
                open_ids.discard(node)
                balance += degree-1
                held_children[parent].append(node)
                queue = [node] if node == 0 or parent in reachable else []
                while queue:
                    child = queue.pop()
                    reachable.add(child)
                    frontier += closed[child][1] - 1
                    queue.extend(held_children.pop(child, ()))
                current = node
                while current in closed and current not in joined:
                    ancestor, expected = closed[current]
                    if child_joins[current] != expected:
                        break
                    joined.add(current)
                    if ancestor < 0:
                        break
                    child_joins[ancestor] += 1
                    current = ancestor
        if 0 in closed:
            for key, predicate in [('root', True), ('visible', not open_ids),
                                   ('balance', balance == 0), ('prefix', frontier == 0),
                                   ('joined', 0 in joined)]:
                if predicate and stops[key] is None:
                    stops[key] = tick
        if 0 in closed and not open_ids:
            if quiet_since is None or changed:
                quiet_since = tick
        else:
            quiet_since = None
        fire_quiet(tick)
    fire_quiet(float('inf'))
    return stops


def run(out, seeds):
    with Path(out).open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['shape','size','seed','workers','jitter','loss','repeat','truth','deliveries','last_close',*RULES])
        for shape, size, seed in itertools.product(SHAPES, (15,63,255),range(seeds)):
            draws = channel_draws(shape,size,seed)
            for workers in (4,16):
                work = workload(shape,size,seed,workers)
                truth = max(work[2])
                for jitter,loss,repeat in itertools.product((0,12,48),(0,.03),(0,1)):
                    events=observe(work,draws,jitter,loss,repeat)
                    first_close = {}
                    for t,k,i,_,_ in events:
                        if k=='close':
                            first_close.setdefault(i,t)
                    # Independent oracle: one first delivery for every true task.
                    full_tick = max(first_close.values()) if len(first_close)==size else None
                    stops=decide(events)
                    assert stops['joined']==stops['prefix']==full_tick
                    assert full_tick is None or full_tick>=truth
                    writer.writerow([shape,size,seed,workers,jitter,loss,repeat,truth,len(events),full_tick,*stops.values()])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',default='traces.csv')
    parser.add_argument('--seeds',type=int,default=64)
    args=parser.parse_args()
    run(args.out,args.seeds)
