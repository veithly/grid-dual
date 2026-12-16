# grid-dual

Find a maximum number of disjoint dominoes on any finite set of integer
grid points. The output also contains a minimum vertex cover. The two
objects have equal size, so the solver's answer can be checked without
trusting its search.

Requires Python 3.10+; no dependencies.

```python
from grid_dual import solve
cells = [(0, 0), (0, 1), (0, 2), (1, 1)]
c = solve(cells)
assert len(c.pairs) == 1
assert c.cover == {(0, 1)}
assert c.verify(cells)
```

A board is an iterable of integer 2-tuples. Negative coordinates, holes
and repeated entries are supported. Adjacency is orthogonal unit distance;
there is no wraparound. The algorithm starts with a greedy matching and
finds augmenting paths by iterative breadth-first search. When none
remain, unreached even sites together with reached odd sites meet every
edge, and none is counted twice along a matched pair. This proves
optimality. Space is O(V) and worst-case time is O(V²) for V distinct
points, assuming constant-time hash operations. Reuse a materialized board
if the original iterable is a generator.

Run `python -B -m unittest -v` in this directory. This includes checking
every subset of a 3-by-4 rectangle against an independent recursive
optimum and rejecting corrupted certificates.
