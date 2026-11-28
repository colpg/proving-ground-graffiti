#!/usr/bin/env python3
"""search.py MAXN [TREE_MAXN] [--jobs J]

Looks for small counterexamples to the nine statements of colpg/proving-ground-graffiti, by
computing every invariant on every connected graph with 2..MAXN vertices (up to isomorphism), and
for the three tree statements on every tree with up to TREE_MAXN vertices.

Each invariant follows the Lean definition in Wow/Lib (or Mathlib), not the usual textbook one,
where the two could differ:

  pathCover   least number of pairwise disjoint vertex sets, each the vertex set of a path, covering all
  bip         most vertices inducing a 2-colourable graph          (Lean: b)
  forest      most vertices inducing an acyclic graph
  tree        most vertices inducing a connected acyclic graph (one vertex counts)
  indN(v)     independence number of the graph induced on the neighbours of v
  L           the mean of indN over the vertices                    (Lean: l)
  avgEcc      the mean eccentricity;  radius: the least eccentricity
  ipath       most vertices inducing a path                         (Lean: path)
  distEven(v) number of vertices at even distance from v, v included
  deg2        the second entry of the degrees sorted upwards
  kappa       least |S| with G - S disconnected (and not empty), or n - 1 if there is none
  tdom        least size of a set in which every vertex has a neighbour
  vc          least vertex cover
  ham         a path through every vertex exists
  c4          four distinct vertices a, b, c, d with ab, bc, cd, da edges

Controls, all printed, and the run fails if one does not hold:
  A. The number of graphs and of connected graphs for each n matches the known counts.
  B. Every invariant is computed a second way, with networkx or by plain brute force, on every
     graph with at most 6 vertices, and the two must agree.
  C. Three false statements are searched the same way and must each yield a counterexample.

A counterexample is printed as an edge list with every invariant, for a human or a Lean proof to
check. "None up to n" is a statement about this search, not a proof of anything.

Reads nothing, writes nothing but its output. Needs networkx and pynauty."""
import itertools, math, sys
from fractions import Fraction
from multiprocessing import Pool
import networkx as nx, pynauty

KNOWN_ALL = {1: 1, 2: 2, 3: 4, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346, 9: 274668}
KNOWN_CONN = {1: 1, 2: 1, 3: 2, 4: 6, 5: 21, 6: 112, 7: 853, 8: 11117, 9: 261080}
PC = [bin(i).count("1") for i in range(1 << 16)]


def pc(x):
    return PC[x & 0xFFFF] + PC[x >> 16]


def graphs(n):
    """All graphs on n vertices up to isomorphism, as tuples of adjacency masks."""
    level = {(): (0,)} if n >= 1 else {}
    cur = [(0,)]
    for m in range(2, n + 1):
        seen = {}
        for adj in cur:
            for nb in range(1 << (m - 1)):
                new = [a | ((nb >> i & 1) << (m - 1)) for i, a in enumerate(adj)] + [nb]
                g = pynauty.Graph(m, adjacency_dict={v: [w for w in range(m) if new[v] >> w & 1] for v in range(m)})
                c = pynauty.certificate(g)
                if c not in seen:
                    lab = pynauty.canon_label(g); pos = {v: i for i, v in enumerate(lab)}
                    can = [0] * m
                    for v in range(m):
                        for w in range(m):
                            if new[v] >> w & 1: can[pos[v]] |= 1 << pos[w]
                    seen[c] = tuple(can)
        cur = list(seen.values())
    return cur


def subsets_info(n, adj):
    """For every vertex subset: edges inside, number of components, 2-colourable."""
    N = 1 << n; edges = [0] * N; comp = [0] * N; bip = [True] * N
    for s in range(1, N):
        low = s & -s; v = low.bit_length() - 1; rest = s ^ low
        edges[s] = edges[rest] + pc(adj[v] & rest)
    for s in range(1, N):
        todo = s; k = 0; ok = True
        while todo:
            start = todo & -todo; side = {0: start, 1: 0}; frontier = start; seen = start; col = 0
            while frontier:
                nxt = 0; f = frontier
                while f:
                    b = f & -f; f ^= b; nxt |= adj[b.bit_length() - 1] & s
                if nxt & side[col]: ok = False
                col ^= 1; new = nxt & ~seen; side[col] |= new; seen |= new; frontier = new
            todo &= ~seen; k += 1
        comp[s] = k; bip[s] = ok
    return edges, comp, bip


def invariants(n, adj):
    full = (1 << n) - 1; N = 1 << n
    edges, comp, bip = subsets_info(n, adj)
    inv = {"n": n, "m": edges[full], "connected": comp[full] == 1}
    inv["bip"] = max(pc(s) for s in range(N) if bip[s])
    inv["forest"] = max(pc(s) for s in range(N) if edges[s] == pc(s) - comp[s])
    inv["tree"] = max(pc(s) for s in range(1, N) if comp[s] == 1 and edges[s] == pc(s) - 1)
    inv["ipath"] = max([0] + [pc(s) for s in range(1, N) if comp[s] == 1 and edges[s] == pc(s) - 1 and all(pc(adj[v] & s) <= 2 for v in range(n) if s >> v & 1)])
    # paths: reach[S] = the vertices at which a path through exactly S can end
    reach = [0] * N
    for v in range(n): reach[1 << v] = 1 << v
    for s in range(1, N):
        if s & (s - 1):
            r = 0
            for v in range(n):
                if s >> v & 1 and adj[v] & reach[s ^ (1 << v)]: r |= 1 << v
            reach[s] = r
    inv["ham"] = reach[full] != 0
    cover = [0] * N
    for s in range(1, N):
        low = s & -s; rest = s ^ low; best = n + 1; t = rest
        while True:
            if reach[t | low]:
                c = 1 + cover[rest ^ t]
                if c < best: best = c
            if t == 0: break
            t = (t - 1) & rest
        cover[s] = best
    inv["pathCover"] = cover[full]
    indN = []
    for v in range(n):
        nb = adj[v]; best = 0; t = nb
        while True:
            if edges[t] == 0 and pc(t) > best: best = pc(t)
            if t == 0: break
            t = (t - 1) & nb
        indN.append(best)
    inv["indN"] = indN; inv["L"] = Fraction(sum(indN), n); inv["maxIndN"] = max(indN)
    dist = []
    for v in range(n):
        d = [None] * n; d[v] = 0; frontier = 1 << v; seen = frontier; k = 0
        while frontier:
            k += 1; nxt = 0; f = frontier
            while f:
                b = f & -f; f ^= b; nxt |= adj[b.bit_length() - 1]
            new = nxt & ~seen
            for w in range(n):
                if new >> w & 1: d[w] = k
            seen |= new; frontier = new
        dist.append(d)
    inv["dist"] = dist
    if inv["connected"]:
        ecc = [max(d) for d in dist]
        inv["radius"] = min(ecc); inv["avgEcc"] = Fraction(sum(ecc), n)
        inv["distEven"] = [sum(1 for x in d if x % 2 == 0) for d in dist]
    degs = sorted(pc(a) for a in adj)
    inv["minDeg"] = degs[0]; inv["deg2"] = degs[1] if n >= 2 else 0
    kappa = n - 1
    for s in range(N):
        rest = full ^ s
        if rest and comp[rest] > 1 and pc(s) < kappa: kappa = pc(s)
    inv["kappa"] = kappa if n >= 2 else 0
    best = None
    for s in range(1, N):
        cov = 0; t = s
        while t:
            b = t & -t; t ^= b; cov |= adj[b.bit_length() - 1]
        if cov == full and (best is None or pc(s) < best): best = pc(s)
    inv["tdom"] = best if best is not None else 0
    inv["vc"] = n - max(pc(s) for s in range(N) if edges[s] == 0)
    inv["c4"] = any(pc(adj[a] & adj[c]) >= 2 for a in range(n) for c in range(a + 1, n))
    inv["isTree"] = inv["connected"] and edges[full] == n - 1
    return inv


def statements(i):
    """For each statement: None if its hypotheses do not hold, else whether its conclusion holds."""
    n = i["n"]; out = {}
    conn2 = i["connected"] and n >= 2
    out["c40"] = (math.ceil(Fraction(i["pathCover"] + i["bip"] + 1, 2)) <= i["forest"]) if conn2 else None
    out["c72"] = (math.ceil(i["avgEcc"] + Fraction(i["maxIndN"], 3)) <= i["tree"]) if conn2 else None
    out["c84"] = (2 * i["radius"] <= i["tree"] * i["minDeg"]) if conn2 and i["minDeg"] > 0 else None
    out["c133"] = (i["radius"] + (1 if i["c4"] else i["L"]) <= i["ipath"]) if conn2 else None
    out["c189"] = i["ham"] if conn2 and max(i["distEven"]) <= 1 + i["deg2"] else None
    out["c199"] = i["ham"] if conn2 and max(i["tree"] - 2, 0) <= i["kappa"] else None
    t = i["isTree"]
    out["c372"] = (Fraction(i["vc"], i["pathCover"] - 1) <= i["tdom"]) if t and n > 2 and i["pathCover"] >= 2 else None
    out["c372_variants_two_paths"] = (i["vc"] <= i["tdom"]) if t and n >= 2 and i["pathCover"] <= 2 else None
    out["c372_variants_regularized"] = (i["vc"] <= i["tdom"] * max(1, i["pathCover"] - 1)) if t and n >= 2 else None
    # Control C: three statements that are false, searched the same way.
    out["CONTROL_every_connected_graph_has_a_hamiltonian_path"] = i["ham"] if conn2 else None
    out["CONTROL_c84_with_3_for_2"] = (3 * i["radius"] <= i["tree"] * i["minDeg"]) if conn2 and i["minDeg"] > 0 else None
    out["CONTROL_vc_at_most_half_tdom_on_trees"] = (2 * i["vc"] <= i["tdom"]) if t and n >= 2 else None
    return out


def second_way(n, adj):
    """The invariants again, by networkx or plain brute force. Small n only."""
    G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from((v, w) for v in range(n) for w in range(v + 1, n) if adj[v] >> w & 1)
    subs = [c for k in range(n + 1) for c in itertools.combinations(range(n), k)]
    H = lambda c: G.subgraph(c)
    o = {"connected": nx.is_connected(G)}
    o["bip"] = max(len(c) for c in subs if nx.is_bipartite(H(c)))
    o["forest"] = max(len(c) for c in subs if len(c) == 0 or nx.is_forest(H(c)))
    o["tree"] = max(len(c) for c in subs if c and nx.is_tree(H(c)))
    is_path = lambda c: len(c) >= 1 and nx.is_tree(H(c)) and max(dict(H(c).degree()).values(), default=0) <= 2
    o["ipath"] = max([0] + [len(c) for c in subs if is_path(c)])
    hp = lambda c: any(all(G.has_edge(p[k], p[k + 1]) for k in range(len(p) - 1)) for p in itertools.permutations(c))
    o["ham"] = hp(tuple(range(n)))
    pathable = {frozenset(c) for c in subs if c and hp(c)}
    def cover(rest):
        if not rest: return 0
        v = min(rest)
        return min(1 + cover(rest - p) for p in pathable if v in p and p <= rest)
    o["pathCover"] = cover(frozenset(range(n)))
    alpha = lambda nodes: max(len(c) for k in range(len(nodes) + 1) for c in itertools.combinations(nodes, k) if not any(G.has_edge(a, b) for a, b in itertools.combinations(c, 2)))
    o["indN"] = [alpha(sorted(G.neighbors(v))) for v in range(n)]
    if o["connected"]:
        e = nx.eccentricity(G); o["radius"] = nx.radius(G); o["avgEcc"] = Fraction(sum(e.values()), n)
        sp = dict(nx.all_pairs_shortest_path_length(G)); o["distEven"] = [sum(1 for w in range(n) if sp[v][w] % 2 == 0) for v in range(n)]
    d = sorted(x for _, x in G.degree()); o["minDeg"] = d[0]; o["deg2"] = d[1] if n >= 2 else 0
    if n >= 2:
        seps = [len(c) for c in subs if len(c) < n and not nx.is_connected(G.subgraph(set(range(n)) - set(c)))]
        o["kappa"] = min(seps + [n - 1])
    else:
        o["kappa"] = 0
    td = [len(c) for c in subs if c and all(any(G.has_edge(v, w) for w in c) for v in range(n))]
    o["tdom"] = min(td) if td else 0
    o["vc"] = min(len(c) for c in subs if all(a in c or b in c for a, b in G.edges()))
    o["c4"] = any(G.has_edge(a, b) and G.has_edge(b, c) and G.has_edge(c, e) and G.has_edge(e, a) for a, b, c, e in itertools.permutations(range(n), 4))
    o["isTree"] = nx.is_tree(G)
    return o


def work(item):
    n, adj = item
    i = invariants(n, adj); s = statements(i)
    return n, adj, {k: v for k, v in s.items()}, i["connected"]


def edges_of(n, adj):
    return [(v, w) for v in range(n) for w in range(v + 1, n) if adj[v] >> w & 1]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    maxn = int(args[0]); tree_maxn = int(args[1]) if len(args) > 1 else 0
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 6
    # control B
    checked = 0
    for n in range(1, min(maxn, 6) + 1):
        for adj in graphs(n):
            a, b = invariants(n, adj), second_way(n, adj)
            for k, v in b.items():
                assert a[k] == v, ("the two ways disagree", n, edges_of(n, adj), k, a[k], v)
            checked += 1
    print("control B: every invariant computed two ways agrees on all %d graphs with at most %d vertices" % (checked, min(maxn, 6)))
    first = {}; applies = {}; total = 0
    with Pool(jobs) as pool:
        for n in range(2, maxn + 1):
            gs = graphs(n); conn = 0
            assert len(gs) == KNOWN_ALL[n], ("control A fails", n, len(gs))
            for n_, adj, s, c in pool.imap_unordered(work, [(n, g) for g in gs], chunksize=64):
                conn += c
                if not c: continue
                total += 1
                for k, v in s.items():
                    if v is None: continue
                    applies[k] = applies.get(k, 0) + 1
                    if v is False and k not in first: first[k] = (n_, adj)
            assert conn == KNOWN_CONN[n], ("control A fails for connected graphs", n, conn)
            print("n = %d: %d graphs, %d connected (both as known); counterexamples so far: %s" % (n, len(gs), conn, sorted(k for k in first if not k.startswith("CONTROL")) or "none"), flush=True)
        if tree_maxn > maxn:
            for n in range(maxn + 1, tree_maxn + 1):
                trees = 0
                items = []
                for T in nx.nonisomorphic_trees(n):
                    adj = [0] * n
                    for v, w in T.edges(): adj[v] |= 1 << w; adj[w] |= 1 << v
                    items.append((n, tuple(adj)))
                for n_, adj, s, c in pool.imap_unordered(work, items, chunksize=16):
                    trees += 1
                    for k, v in s.items():
                        if v is None or not (k.startswith("c372") or k == "CONTROL_vc_at_most_half_tdom_on_trees"): continue
                        applies["trees only: " + k] = applies.get("trees only: " + k, 0) + 1
                        if v is False and k not in first: first[k] = (n_, adj)
                print("trees with %d vertices: %d; counterexamples so far: %s" % (n, trees, sorted(k for k in first if not k.startswith("CONTROL")) or "none"), flush=True)
    for k in ("CONTROL_every_connected_graph_has_a_hamiltonian_path", "CONTROL_c84_with_3_for_2", "CONTROL_vc_at_most_half_tdom_on_trees"):
        assert k in first, "control C fails: no counterexample to the false statement " + k
    print("control C: each of the three false statements has a counterexample, the first at n = %s" % [first[k][0] for k in sorted(first) if k.startswith("CONTROL")])
    print("statements and the number of graphs their hypotheses hold on:")
    for k in sorted(applies):
        if "CONTROL" not in k: print("  %-44s %8d   %s" % (k, applies[k], "COUNTEREXAMPLE" if k.split(": ")[-1] in first else "none found"))
    for k, (n, adj) in sorted(first.items()):
        if k.startswith("CONTROL"): continue
        i = invariants(n, adj)
        print("\nCOUNTEREXAMPLE to %s: n = %d, edges %s" % (k, n, edges_of(n, adj)))
        print("  " + ", ".join("%s=%s" % (x, i[x]) for x in ("pathCover", "bip", "forest", "tree", "ipath", "ham", "radius", "avgEcc", "maxIndN", "L", "minDeg", "deg2", "kappa", "tdom", "vc", "c4", "distEven") if x in i))


if __name__ == "__main__":
    main()
