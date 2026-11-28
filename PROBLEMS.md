# The problems

Written by `tools/import_wow.py`. The descriptions are this goal's own, from `words.toml`: each says
what the Lean statement says, and the Lean statement is what is judged. Every graph is finite and
simple, and "induces" means: take those vertices and every edge of the graph between them.

| Problem | Conjecture | Their theorem | In our words |
| --- | --- | --- | --- |
| `c40` | 40 | `WrittenOnTheWallII.GraphConjecture40.conjecture40` | For a connected graph on at least 2 vertices: the largest set of vertices that induces a forest has at least ceil((p + b + 1) / 2) vertices, where p is the least number of vertex-disjoint paths that cover every vertex, and b is the size of the largest set of vertices that induces a bipartite graph. |
| `c72` | 72 | `WrittenOnTheWallII.GraphConjecture72.conjecture72` | For a connected graph on at least 2 vertices: the largest set of vertices that induces a tree has at least ceil(e + m / 3) vertices, where e is the average eccentricity of a vertex, and m is the largest value, over the vertices v, of the independence number of the graph induced on the neighbours of v. |
| `c84` | 84 | `WrittenOnTheWallII.GraphConjecture84.conjecture84` | For a connected graph on at least 2 vertices whose minimum degree is positive: the largest set of vertices that induces a tree has at least 2 * (radius) / (minimum degree) vertices. |
| `c133` | 133 | `WrittenOnTheWallII.GraphConjecture133.conjecture133` | For a connected graph on at least 2 vertices: a longest induced path has at least radius + L^c vertices. Here L is the average, over the vertices v, of the independence number of the graph induced on the neighbours of v, and c is 0 if the graph contains a cycle of length 4 (chords allowed) and 1 if it does not. |
| `c189` | 189 | `WrittenOnTheWallII.GraphConjecture189.conjecture189` | For a connected graph on at least 2 vertices: if, for every vertex v, the number of vertices at even distance from v (v itself included) is at most 1 plus the second smallest degree, then the graph has a Hamiltonian path. |
| `c199` | 199 | `WrittenOnTheWallII.GraphConjecture199.conjecture199` | For a connected graph on at least 2 vertices: if the size of the largest set of vertices that induces a tree, less 2 (and not below 0), is at most the vertex connectivity, then the graph has a Hamiltonian path. |
| `c372` | 372 | `WrittenOnTheWallII.GraphConjecture372.conjecture372` | For a tree on more than 2 vertices that one path cannot cover (its path cover number p is at least 2): the vertex cover number divided by p - 1 is at most the total domination number, the least size of a set in which every vertex has a neighbour. |
| `c372_variants_two_paths` | 372 | `WrittenOnTheWallII.GraphConjecture372.conjecture372.variants.two_paths` | For a tree on at least 2 vertices that two vertex-disjoint paths can cover (path cover number at most 2): the vertex cover number is at most the total domination number. |
| `c372_variants_regularized` | 372 | `WrittenOnTheWallII.GraphConjecture372.conjecture372.variants.regularized` | For a tree on at least 2 vertices: the vertex cover number is at most the total domination number times max(1, p - 1), where p is the path cover number. |
