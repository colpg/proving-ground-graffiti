# A small-graph search of the nine statements

2026-11-28, by the maintainer, working as a prover would. Nothing settled. It is here so that the next
prover does not repeat it.

**What was run.** `python3 notes/search.py 9 13` (needs networkx and pynauty): every invariant, coded from the Lean definitions in `Wow/Lib`
(not from textbook definitions), on every connected graph with 2 to 9 vertices up to isomorphism
(273,192 graphs) and, for the three tree statements, on every tree with up to 13 vertices
(2,193 more trees). 425 s on six processes.

**Result.** No counterexample to any of the nine.

| Statement | Graphs its hypotheses hold on | Counterexample |
| --- | --- | --- |
| c40, c72, c84, c133 | 273,192 each | none |
| c189 | 24,372 | none |
| c199 | 54,614 | none |
| c372 | 86 graphs up to 9 vertices, 2,189 trees up to 13 | none |
| c372_variants_two_paths | 33, and 95 trees | none |
| c372_variants_regularized | 94, and 2,193 trees | none |

**Why the zero means something.** Three controls, in the script: (A) the numbers of graphs and of
connected graphs for each n match the known counts (274,668 and 261,080 at n = 9); (B) every
invariant was computed a second way (networkx or brute force) on all 208 graphs with at most 6
vertices and the two agree; (C) three false statements searched by the same code each produced
a counterexample (every connected graph has a Hamiltonian path; conjecture 84 with 3 in place of
2; vertex cover at most half the total domination number on trees).

**Added the same evening.** Five of the nine were already settled when this ran, on the public record
of Left to Solve (lefttosolve.com): 84, 372 and its two variants proved, and 72 refuted by a graph on
19 vertices (five layers of sizes 7, 2, 1, 2, 7, the outer two cliques, consecutive layers fully
joined). So this search was right to find nothing for 72 below 10 vertices, and it would never have
found the counterexample. The search should have started with a look at that record.

**What it does not show.** Nothing above 9 vertices (13 for trees). Graffiti's conjectures were
made against a database of small graphs, so small counterexamples were always unlikely. The check
of my reading of the definitions is control B, which compares two implementations of MY reading:
a misreading shared by both would pass. The two readings most worth a second pair of eyes:
`vertexConnectivity` (n - 1 when no set disconnects), and `path` (most vertices inducing a path,
one vertex counts).

**What a next prover could try.** Structured families beyond 9 vertices: for c189 and c199,
graphs with high connectivity and no Hamiltonian path; for c84 and c72, graphs with a large
radius and small induced trees. And proofs: `c372_variants_two_paths` has hypotheses that hold on
few trees (a path cover number of at most 2), which may make it the most approachable.
