# The problems

Written by `tools/import_wow.py`. The descriptions are this goal's own, from `words.toml`: each says
what the Lean statement says, and the Lean statement is what is judged. Every graph is finite and
simple, and "induces" means: take those vertices and every edge of the graph between them.

| Problem | Conjecture | Their theorem | In our words |
| --- | --- | --- | --- |
| `c40` | 40 | `WrittenOnTheWallII.GraphConjecture40.conjecture40` | For a connected graph on at least 2 vertices: the largest set of vertices that induces a forest has at least ceil((p + b + 1) / 2) vertices, where p is the least number of vertex-disjoint paths that cover every vertex, and b is the size of the largest set of vertices that induces a bipartite graph. |
| `c133` | 133 | `WrittenOnTheWallII.GraphConjecture133.conjecture133` | For a connected graph on at least 2 vertices: a longest induced path has at least radius + L^c vertices. Here L is the average, over the vertices v, of the independence number of the graph induced on the neighbours of v, and c is 0 if the graph contains a cycle of length 4 (chords allowed) and 1 if it does not. |
| `c189` | 189 | `WrittenOnTheWallII.GraphConjecture189.conjecture189` | For a connected graph on at least 2 vertices: if, for every vertex v, the number of vertices at even distance from v (v itself included) is at most 1 plus the second smallest degree, then the graph has a Hamiltonian path. |
| `c199` | 199 | `WrittenOnTheWallII.GraphConjecture199.conjecture199` | For a connected graph on at least 2 vertices: if the size of the largest set of vertices that induces a tree, less 2 (and not below 0), is at most the vertex connectivity, then the graph has a Hamiltonian path. |
