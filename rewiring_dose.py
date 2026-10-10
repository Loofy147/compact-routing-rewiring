#!/usr/bin/env python3
"""
Paired test of 'structure enters W_min(B,T)':
start from the Prism (3-regular, 1D structure) and progressively apply S
degree-preserving double-edge swaps. Within a replicate, each higher-dose graph
continues the same accepted-swap sequence; candidate-label search randomness is
paired across doses. The experiment remains exploratory, not a proof of a
minimum or a causal law.
Part B: does local labeling improvement shrink the random-cubic run count?
"""
import sys, random, math, time
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from routing_frontier import (gen_prism, gen_cubic, gen_tree3, connected, analyze,
                              runs_per_node, apsp, allowed_masks)

def swap_rewire_doses(adj, doses, rng):
    """Apply one shared sequence of accepted double-edge swaps and snapshot each dose.

    Every higher-dose graph is a continuation of the same replicate's lower-dose
    graph. The returned count is the number of accepted swaps, not just the target.
    The finite proposal budget makes incomplete doses observable rather than hidden.
    """
    raw_doses = list(doses)
    if any(isinstance(s, bool) or not isinstance(s, (int, np.integer)) for s in raw_doses):
        raise ValueError("swap doses must be non-negative integers")
    requested = sorted(set(int(s) for s in raw_doses))
    if any(s < 0 for s in requested):
        raise ValueError("swap doses must be non-negative integers")
    if not requested:
        return {}

    n = len(adj)
    A = [set(a) for a in adj]
    edges = [(u, v) for u in range(n) for v in A[u] if u < v]
    max_swaps = requested[-1]
    if max_swaps and len(edges) < 2:
        raise ValueError("at least two edges are required for a double-edge swap")
    max_tries = max(1, max_swaps) * 300
    done = tries = 0
    snapshots = {}

    for target in requested:
        while done < target and tries < max_tries:
            tries += 1
            i, j = rng.sample(range(len(edges)), 2)
            a, b = edges[i]
            c, d = edges[j]
            if rng.random() < 0.5:
                c, d = d, c
            # Four distinct endpoints and absent replacement edges prevent loops
            # and parallel edges while preserving each vertex degree.
            if len({a, b, c, d}) < 4 or d in A[a] or b in A[c]:
                continue

            A[a].remove(b); A[b].remove(a)
            A[c].remove(d); A[d].remove(c)
            A[a].add(d); A[d].add(a)
            A[c].add(b); A[b].add(c)
            if not connected([sorted(s) for s in A]):
                # Roll back exactly the rejected proposal.
                A[a].add(b); A[b].add(a)
                A[c].add(d); A[d].add(c)
                A[a].remove(d); A[d].remove(a)
                A[c].remove(b); A[b].remove(c)
                continue

            edges[i] = (min(a, d), max(a, d))
            edges[j] = (min(c, b), max(c, b))
            done += 1

        snapshots[target] = ([sorted(neighbors) for neighbors in A], done)

    return snapshots


def swap_rewire(adj, nswaps, rng):
    """Compatibility wrapper; returns (graph, accepted_swap_count)."""
    if not isinstance(nswaps, int) or nswaps < 0:
        raise ValueError("nswaps must be a non-negative integer")
    graph, done = swap_rewire_doses(adj, [nswaps], rng)[nswaps]
    return graph, done

def lam2(adj):
    n = len(adj); M = np.zeros((n, n))
    for u in range(n):
        for w in adj[u]: M[u, w] = 1
    return float(np.sort(np.linalg.eigvalsh(M))[-2])

def partA(n=256, seeds=3):
    doses = (0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 768)
    edge_count = 3*n//2
    print(f"=== A: paired rewiring dose-response at n={n} (3-regular, {edge_count} edges) ===")
    print("Each replicate is one progressive swap sequence; label-search randomness is paired across doses.")
    hdr = f"{'requested':>9} {'accepted mean (range)':>22} {'swaps/|E|':>10} {'runs/node mean':>15} {'max':>5} {'lambda2(adj)':>13} {'diameter':>9} {'mean dist':>10}"
    print(hdr)
    rows = {dose: [] for dose in doses}

    for sd in range(seeds):
        snapshots = swap_rewire_doses(
            gen_prism(n), doses, random.Random(1000 + sd)
        )
        for dose in doses:
            adj, accepted = snapshots[dose]
            # Reuse the same candidate roots and random-label baselines for the
            # same replicate at every dose; the graph structure is the treatment.
            a = analyze(adj, random.Random(5000 + sd))
            if a['edges'] != edge_count or any(len(neighbors) != 3 for neighbors in adj):
                raise AssertionError("degree/edge-count invariant failed during rewiring")
            rows[dose].append({
                'accepted': accepted,
                'mean': a['mean'],
                'mx': a['mx'],
                'lambda2': lam2(adj),
                'diameter': int(a['D'].max()),
                'mean_dist': float(a['D'].sum())/(n*(n-1)),
            })

    for dose in doses:
        vals = rows[dose]
        accepted = [x['accepted'] for x in vals]
        mean = lambda key: sum(x[key] for x in vals)/len(vals)
        accepted_label = f"{mean('accepted'):.1f} ({min(accepted)}-{max(accepted)})"
        print(
            f"{dose:>9} {accepted_label:>22} {mean('accepted')/edge_count:>10.3f} "
            f"{mean('mean'):>15.2f} {max(x['mx'] for x in vals):>5} "
            f"{mean('lambda2'):>13.3f} {mean('diameter'):>9.1f} "
            f"{mean('mean_dist'):>10.2f}"
        )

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
