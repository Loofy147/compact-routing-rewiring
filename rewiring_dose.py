#!/usr/bin/env python3
"""
One-factor test of 'structure enters W_min(B,T)':
start from the Prism (3-regular, 1D structure) and apply S degree-preserving
double-edge swaps. n, degree (3), edge count (3n/2), representation, and the
labeling-search budget are identical at every S. Only the amount of random
rewiring changes.
Part B: does a much stronger labeling search shrink the random-cubic run count?
"""
import sys, random, math, time
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from routing_frontier import (gen_prism, gen_cubic, gen_tree3, connected, analyze,
                              runs_per_node, apsp, allowed_masks)

def swap_rewire(adj, nswaps, rng):
    n = len(adj); A = [set(a) for a in adj]
    edges = [(u, v) for u in range(n) for v in A[u] if u < v]
    done = tries = 0
    while done < nswaps and tries < max(1, nswaps) * 300:
        tries += 1
        i, j = rng.sample(range(len(edges)), 2)
        a, b = edges[i]; c, d = edges[j]
        if rng.random() < 0.5: c, d = d, c
        if len({a, b, c, d}) < 4 or d in A[a] or b in A[c]: continue
        A[a].remove(b); A[b].remove(a); A[c].remove(d); A[d].remove(c)
        A[a].add(d); A[d].add(a); A[c].add(b); A[b].add(c)
        if not connected([sorted(s) for s in A]):
            A[a].add(b); A[b].add(a); A[c].add(d); A[d].add(c)
            A[a].remove(d); A[d].remove(a); A[c].remove(b); A[b].remove(c)
            continue
        edges[i] = (min(a, d), max(a, d)); edges[j] = (min(c, b), max(c, b)); done += 1
    return [sorted(s) for s in A], done

def lam2(adj):
    n = len(adj); M = np.zeros((n, n))
    for u in range(n):
        for w in adj[u]: M[u, w] = 1
    return float(np.sort(np.linalg.eigvalsh(M))[-2])

def partA(n=256, seeds=3):
    print(f"=== A: dose-response at n={n}  (3-regular, {3*n//2} edges at every row) ===")
    print(f"{'swaps':>6} {'frac of edges':>13} {'runs/node mean':>15} {'max':>5} {'lambda2(adj)':>13} {'diameter':>9} {'mean dist':>10}")
    for S in (0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 768):
        ms = []; mx = []; l2 = []; dm = []; md = []
        for sd in range(seeds):
            rng = random.Random(1000*S + sd)
            adj, done = swap_rewire(gen_prism(n), S, rng)
            a = analyze(adj, rng)
            ms.append(a['mean']); mx.append(a['mx']); l2.append(lam2(adj))
            dm.append(int(a['D'].max())); md.append(float(a['D'].sum())/(n*(n-1)))
        f = lambda x: sum(x)/len(x)
        print(f"{S:>6} {S/(3*n//2):>13.3f} {f(ms):>15.2f} {max(mx):>5} {f(l2):>13.3f} {f(dm):>9.1f} {f(md):>10.2f}")
    print("  reference at same n: Tree3 ~2.6 runs/node, random cubic (pairing model) ~51.9 (earlier run)")

def local_search(allowed, order, rng, iters):
    n = len(order); cur = sum(runs_per_node(allowed, order)); start = cur
    for _ in range(iters):
        o = order.tolist(); L = rng.randint(1, 8); i = rng.randrange(n-L+1)
        seg = o[i:i+L]; del o[i:i+L]; j = rng.randrange(len(o)+1); o[j:j] = seg
        o = np.array(o); c = sum(runs_per_node(allowed, o))
        if c <= cur: order, cur = o, c
    return start/n, cur/n

def partB(n=128, iters=2500):
    print(f"\n=== B: is Cubic's run count an artefact of weak labeling search?  n={n}, {iters} local-search moves ===")
    rng = random.Random(5)
    for name, adj in (('Tree3', gen_tree3(n, rng)), ('Cubic', gen_cubic(n, rng))):
        a = analyze(adj, rng); t0 = time.time()
        before, after = local_search(a['allowed'], a['order'], rng, iters)
        print(f"  {name:<6} candidates-best {before:6.2f} runs/node -> after local search {after:6.2f}   ({100*(1-after/before):.1f}% lower, {time.time()-t0:.0f}s)")

if __name__ == '__main__':
    t0 = time.time(); partA(); partB(); print(f"\n[done in {time.time()-t0:.0f}s]")
