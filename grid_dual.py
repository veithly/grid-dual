"""Exact domino packing and minimum vertex cover for finite lattice subsets."""
from collections import deque
from dataclasses import dataclass
from typing import Iterable

Point = tuple[int, int]
Edge = tuple[Point, Point]


def _points(cells: Iterable[Point]) -> frozenset[Point]:
    out = set()
    for cell in cells:
        if (type(cell) is not tuple or len(cell) != 2
                or any(type(v) is not int for v in cell)):
            raise ValueError('Expected integer coordinate pairs')
        out.add(cell)
    return frozenset(out)


def _neighbors(p: Point) -> tuple[Point, ...]:
    i, j = p
    return ((i, j+1), (i+1, j), (i, j-1), (i-1, j))


@dataclass(frozen=True)
class Certificate:
    pairs: tuple[Edge, ...]
    cover: frozenset[Point]

    def verify(self, cells: Iterable[Point]) -> bool:
        """Check both certificates, without running a matching algorithm."""
        board = _points(cells)
        if len(self.pairs) != len(self.cover) or not self.cover <= board:
            return False
        visited = set()
        for x, y in self.pairs:
            if x not in board or y not in board or y not in _neighbors(x):
                return False
            if x in visited or y in visited:
                return False
            visited.update((x, y))
        exposed = board - self.cover
        return not any(q in exposed for p in exposed for q in _neighbors(p))


def solve(cells: Iterable[Point]) -> Certificate:
    """Find a maximum matching and a minimum cover, using iterative BFS."""
    board = _points(cells)
    left = sorted(p for p in board if sum(p) % 2 == 0)
    links = {x: tuple(y for y in _neighbors(x) if y in board) for x in left}
    L, R = {}, {}
    # A greedy pass is enough for many rectangular boards.
    for x in left:
        for y in links[x]:
            if y not in R:
                L[x], R[y] = y, x
                break
    while True:
        queue = deque(x for x in left if x not in L)
        reachable = set(queue)
        parent = {}
        end = None
        while queue and end is None:
            x = queue.popleft()
            for y in links[x]:
                if y in parent:
                    continue
                parent[y] = x
                if y not in R:
                    end = y
                    break
                z = R[y]
                if z not in reachable:
                    queue.append(z)
                    reachable.add(z)
        if end is None:
            # For every edge either its left endpoint was never reached,
            # or its right endpoint is among the vertices reached by BFS.
            cover = (set(left) - reachable) | set(parent)
            return Certificate(tuple(sorted(L.items())), frozenset(cover))
        while end is not None:
            x = parent[end]
            previous = L.get(x)
            L[x], R[end] = end, x
            end = previous
