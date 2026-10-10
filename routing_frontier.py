#!/usr/bin/env python3
"""
Compact-routing probe.

Question: for a transition system = graph G, how much per-node state does a
target-indexed next-hop policy need, and at what online work, as a function of
the STRUCTURE of G (not just its size or degree)?

Representation (same for every topology, target-oblivious):
  - targets get labels 0..n-1 (the label is L = f(T): chosen from the graph)
  - node u stores its next-hop port as a function of the target label,
    compressed as runs (intervals of labels sharing one valid port)
  - full target-indexed table = n-1 entries per node, 1 probe per hop (W=1)
  - compressed = r runs per node, ~log2(r+1) probes per hop (binary search)

Ports: any neighbour on SOME shortest path is valid, so greedy run-merging
(optimal for a fixed label order) picks tie-breaks to minimise runs.
Label order is searched with the SAME small candidate set for every topology.
=> reported run counts are UPPER BOUNDS on the true minimum, not lower bounds.
"""
import random, math, sys, time
from collections import deque
import numpy as np

# ------------------------------------------------------------------ graphs
def connected(adj):
    n = len(adj); seen = [False]*n; seen[0] = True; q = deque([0]); c = 1
    while q:
        u = q.popleft()
        for w in adj[u]:
            if not seen[w]:
                seen[w] = True; c += 1; q.append(w)
    return c == n

def gen_tree3(n, rng):
    """random tree with max degree 3 (degree-matched control for 3-regular)"""
    adj = [[] for _ in range(n)]; avail = [0]
    for i in range(1, n):
        j = rng.choice(avail)
        adj[i].append(j); adj[j].append(i)
        if len(adj[j]) >= 3: avail.remove(j)
        avail.append(i)
    return [sorted(a) for a in adj]

def gen_cubic(n, rng):
    """Generate a simple connected 3-regular graph by rejection sampling.

    This generator is defined only for even n >= 4. Reject invalid inputs
    explicitly rather than allowing an impossible instance to loop forever.
    """
    if n < 4 or n % 2:
        raise ValueError("gen_cubic requires an even n >= 4")
    while True:
        stubs = [i for i in range(n) for _ in range(3)]
        rng.shuffle(stubs)
        adj = [set() for _ in range(n)]; ok = True
        for a in range(0, len(stubs), 2):
            u, v = stubs[a], stubs[a+1]
            if u == v or v in adj[u]: ok = False; break
            adj[u].add(v); adj[v].add(u)
        if ok:
            A = [sorted(s) for s in adj]
            if connected(A): return A

def gen_prism(n):
    """Generate an n-vertex circular ladder (3-regular prism graph)."""
    if n < 6 or n % 2:
        raise ValueError("gen_prism requires an even n >= 6")
    m = n // 2; adj = [set() for _ in range(n)]
    for i in range(m):
        for s in (0, 1):
            u = i + s*m; v = (i+1) % m + s*m
            adj[u].add(v); adj[v].add(u)
        adj[i].add(i+m); adj[i+m].add(i)
    return [sorted(s) for s in adj]

def gen_geometric(n, rng):
    """Return the Euclidean MST and Gabriel graph over shared random points."""
    if n < 2:
        raise ValueError("gen_geometric requires n >= 2")
    P = np.array([(rng.random(), rng.random()) for _ in range(n)])
    G = P @ P.T; sq = np.diag(G).copy()
    idx = np.arange(n)
    gab = [[] for _ in range(n)]
    for i in range(n):
        dot = sq[None, :] - G - G[i][None, :] + G[i][:, None]   # (pk-pi).(pk-pj)
        dot[:, i] = np.inf; dot[idx, idx] = np.inf
        mn = dot.min(axis=1)
        for j in range(i+1, n):
            if mn[j] >= -1e-12:
                gab[i].append(j); gab[j].append(i)
    d2 = sq[:, None] + sq[None, :] - 2*G
    intree = np.zeros(n, bool); intree[0] = True
    best = d2[0].copy(); par = np.zeros(n, int)
    mst = [[] for _ in range(n)]
    for _ in range(n-1):
        b = np.where(intree, np.inf, best); u = int(np.argmin(b))
        intree[u] = True; mst[u].append(int(par[u])); mst[int(par[u])].append(u)
        upd = (d2[u] < best) & ~intree
        best[upd] = d2[u][upd]; par[upd] = u
    mst = [sorted(a) for a in mst]; gab = [sorted(a) for a in gab]
    assert connected(mst) and connected(gab)
    return mst, gab

# ------------------------------------------------------------------ distances / valid ports
def apsp(adj):
    n = len(adj); D = np.empty((n, n), dtype=np.int32)
    for s in range(n):
        d = [-1]*n; d[s] = 0; q = deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if d[w] < 0: d[w] = d[u]+1; q.append(w)
        D[s] = d
    return D

def allowed_masks(adj, D):
    """allowed[u][t] = bitmask over u's neighbour indices lying on a shortest path to t"""
    n = len(adj); out = []
    for u in range(n):
        a = np.zeros(n, dtype=np.int64); du = D[u] - 1
        for k, w in enumerate(adj[u]):
            a |= ((D[w] == du).astype(np.int64) << k)
        out.append(a)
    return out

# ------------------------------------------------------------------ labelings
def dfs_pre(adj, root):
    seen = [False]*len(adj); order = []; st = [root]
    while st:
        u = st.pop()
        if seen[u]: continue
        seen[u] = True; order.append(u)
        for w in reversed(adj[u]):
            if not seen[w]: st.append(w)
    return order

def bfs_order(adj, root):
    seen = [False]*len(adj); seen[root] = True; q = deque([root]); order = []
    while q:
        u = q.popleft(); order.append(u)
        for w in adj[u]:
            if not seen[w]: seen[w] = True; q.append(w)
    return order

def bfs_tree_dfs(adj, root):
    n = len(adj); seen = [False]*n; seen[root] = True; ch = [[] for _ in range(n)]; q = deque([root])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if not seen[w]: seen[w] = True; ch[u].append(w); q.append(w)
    order = []; st = [root]
    while st:
        u = st.pop(); order.append(u)
        for w in reversed(ch[u]): st.append(w)
    return order

def candidate_labelings(adj, rng, n_roots=5):
    n = len(adj); out = {'identity': np.arange(n)}
    for r in rng.sample(range(n), min(n_roots, n)):
        out[f'dfs@{r}'] = np.array(dfs_pre(adj, r))
        out[f'bfs@{r}'] = np.array(bfs_order(adj, r))
        out[f'bfstree-dfs@{r}'] = np.array(bfs_tree_dfs(adj, r))
    L = np.zeros((n, n))
    for u in range(n):
        for w in adj[u]: L[u, w] = -1
        L[u, u] = len(adj[u])
    _, vecs = np.linalg.eigh(L)
    out['spectral'] = np.argsort(vecs[:, 1])
    return out

# ------------------------------------------------------------------ runs
def greedy_runs(seq):
    """optimal partition of seq (bitmasks of allowed ports) into runs with a common allowed port"""
    runs = []; cur = seq[0]; start = 0
    for i in range(1, len(seq)):
        m = cur & seq[i]
        if m: cur = m
        else:
            runs.append((start, i-start, cur)); cur = seq[i]; start = i
    runs.append((start, len(seq)-start, cur))
    return runs

def count_runs(seq):
    c = 1; cur = seq[0]
    for m in seq[1:]:
        x = cur & m
        if x: cur = x
        else: c += 1; cur = m
    return c

def runs_per_node(allowed, order):
    n = len(order); inv = np.empty(n, int); inv[order] = np.arange(n); res = []
    for u in range(n):
        arr = np.delete(allowed[u][order], inv[u]).tolist()
        res.append(count_runs(arr))
    return res

def best_labeling(adj, allowed, rng):
    cands = candidate_labelings(adj, rng)
    best = None
    for name, order in cands.items():
        rn = runs_per_node(allowed, order)
        tot = sum(rn)
        if best is None or tot < best[0]: best = (tot, name, order, rn)
    n = len(adj)
    rand_means = []
    for _ in range(2):
        o = np.array(rng.sample(range(n), n)); rand_means.append(sum(runs_per_node(allowed, o))/n)
    return best[1], best[2], best[3], sum(rand_means)/len(rand_means)

# ------------------------------------------------------------------ lossy policy under a runs budget r
def node_data(adj, allowed, order):
    data = []; ol = order.tolist()
    for u in range(len(adj)):
        tg = [t for t in ol if t != u]
        data.append((tg, greedy_runs(allowed[u][tg].tolist())))
    return data

def build_policy(adj, allowed, data, r):
    n = len(adj); nxt = [None]*n
    for u in range(n):
        tg, runs = data[u]
        row = [-1]*n
        keep = sorted(range(len(runs)), key=lambda i: -runs[i][1])[:r]
        for i in keep:
            s, l, m = runs[i]; k = (m & -m).bit_length() - 1
            for p in range(s, s+l): row[tg[p]] = adj[u][k]
        rem = [t for t in tg if row[t] < 0]
        if rem:
            cnt = [0]*len(adj[u]); a = allowed[u]
            for t in rem:
                m = int(a[t])
                for k in range(len(cnt)):
                    if (m >> k) & 1: cnt[k] += 1
            kd = max(range(len(cnt)), key=lambda k: cnt[k])
            for t in rem: row[t] = adj[u][kd]
        row[u] = u; nxt[u] = row
    return nxt

def evaluate(nxt, D, pairs):
    n = len(nxt); ar = np.arange(n)
    N = np.array(nxt)
    Dn = D[N, ar[None, :]]
    off = ~np.eye(n, dtype=bool)
    valid = float(((Dn == D - 1) & off).sum()) / float(off.sum())
    succ = 0; st = 0.0
    for s, t in pairs:
        u = s; hops = 0; seen = bytearray(n); seen[u] = 1; ok = False
        while True:
            if u == t: ok = True; break
            v = nxt[u][t]
            if seen[v]: break
            seen[v] = 1; u = v; hops += 1
        if ok: succ += 1; st += hops / D[s, t]
    return valid, succ/len(pairs), (st/succ if succ else float('nan'))

# ------------------------------------------------------------------ experiments
def analyze(adj, rng):
    n = len(adj); D = apsp(adj); allowed = allowed_masks(adj, D)
    name, order, rn, randmean = best_labeling(adj, allowed, rng)
    e = sum(len(a) for a in adj)//2; md = max(len(a) for a in adj)
    return dict(n=n, adj=adj, D=D, allowed=allowed, name=name, order=order, rn=rn,
                mean=sum(rn)/n, mx=max(rn), randmean=randmean, edges=e, maxdeg=md)

def make_topologies(n, rng, rep):
    mst, gab = gen_geometric(n, rng)
    t = {'Tree3': gen_tree3(n, rng), 'MST': mst, 'Cubic': gen_cubic(n, rng), 'Gabriel': gab}
    if rep == 0: t['Prism'] = gen_prism(n)
    return t

def part1():
    print("=== PART 1: EXACT next-hop routing  (state needed vs n, per topology) ===")
    print("run counts are achievable exact policies for the selected labeling, not proven minima")
    print("label search evaluates the same candidate families; bit figures are payload estimates")
    hdr = f"{'n':>4} {'topology':<8} {'edges':>5} {'maxdeg':>6} {'runs/node mean (range)':>26} {'max':>5} {'rand-label mean':>15} {'run payload bits/node est.':>27} {'table payload bits/node':>25} {'comp/full':>9} {'probes/hop':>10}"
    print(hdr)
    rng = random.Random(2026)
    for n in (64, 128, 256, 512):
        reps = 3 if n <= 256 else 2
        acc = {}
        for rep in range(reps):
            for name, adj in make_topologies(n, rng, rep).items():
                a = analyze(adj, rng); acc.setdefault(name, []).append(a)
        for name in ('Tree3', 'MST', 'Cubic', 'Prism', 'Gabriel'):
            L = acc[name]; means = [a['mean'] for a in L]
            mean = sum(means)/len(means); mx = max(a['mx'] for a in L)
            rm = sum(a['randmean'] for a in L)/len(L)
            md = max(a['maxdeg'] for a in L); e = sum(a['edges'] for a in L)/len(L)
            pb = max(1, math.ceil(math.log2(md)))
            ib = max(1, math.ceil(math.log2(n-1)))
            # Payload-only estimate: each run stores a start rank and one port.
            # The run-count header and global label-map storage are excluded.
            comp = mean*(ib+pb); full = (n-1)*pb
            probes = math.ceil(math.log2(mx+1))
            rng_s = f"{mean:6.2f} ({min(means):.1f}-{max(means):.1f})"
            print(f"{n:>4} {name:<8} {e:>5.0f} {md:>6} {rng_s:>26} {mx:>5} {rm:>15.1f} {comp:>27.0f} {full:>25.0f} {comp/full:>9.3f} {probes:>10}")
        print()

def part2(n=256, npairs=1500):
    print(f"=== PART 2: LOSSY frontier at n={n}: only r runs/node kept, uncovered targets -> best default port ===")
    rng = random.Random(99)
    topo = make_topologies(n, rng, 0)
    names = ['Tree3', 'MST', 'Cubic', 'Prism', 'Gabriel']
    max_degree = max(len(neighbors) for graph in topo.values() for neighbors in graph)
    port_bits = max(1, math.ceil(math.log2(max_degree)))
    label_bits = max(1, math.ceil(math.log2(n-1)))
    pairs = []
    while len(pairs) < npairs:
        s, t = rng.randrange(n), rng.randrange(n)
        if s != t: pairs.append((s, t))
    info = {}
    for nm in names:
        a = analyze(topo[nm], rng)
        a['data'] = node_data(a['adj'], a['allowed'], a['order']); info[nm] = a
        print(f"  {nm:<8} edges={a['edges']:>4} maxdeg={a['maxdeg']} best-labeling={a['name']:<16} exact needs max {a['mx']} runs (mean {a['mean']:.2f})")
    rs = [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64]
    print(f"\n r  B(bits/node; {port_bits}-bit ports) | per-hop validity % / route-success % / mean stretch (success only)")
    print(f"Bit model: {label_bits} bits/run-start rank over n-1 targets; {port_bits} bits/port "
          f"(shared safe width from max degree {max_degree}); ceil(log2(r+1)) bits for run count.")
    print("This is a conservative per-node budget bound; it excludes global labeling metadata and runtime rank-adjustment work.")
    print(f"{'':>3}{'':>29}| " + " | ".join(f"{nm:^22}" for nm in names))
    for r in rs:
        run_count_bits = max(1, math.ceil(math.log2(r+1)))
        budget_bits = r*(label_bits+port_bits) + run_count_bits
        cells = []
        for nm in names:
            a = info[nm]
            nxt = build_policy(a['adj'], a['allowed'], a['data'], r)
            v, s, st = evaluate(nxt, a['D'], pairs)
            cells.append(f"{100*v:5.1f}/{100*s:5.1f}/{st:5.2f}   ")
        print(f"{r:>3} {budget_bits:>28} | " + " | ".join(cells))

if __name__ == '__main__':
    t0 = time.time()
    part1(); part2()
    print(f"\n[done in {time.time()-t0:.0f}s]")
