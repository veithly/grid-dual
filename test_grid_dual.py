from functools import cache
import random
import unittest
from grid_dual import Certificate, solve

@cache
def brute(s):
    if not s:
        return 0
    a = min(s)
    t = s - {a}
    best = brute(t)
    for b in t:
        if abs(a[0]-b[0]) + abs(a[1]-b[1]) == 1:
            best = max(best, 1 + brute(t - {b}))
    return best

class PackingTests(unittest.TestCase):
    def test_exhaustive_3x4(self):
        for mask in range(1 << 12):
            s = frozenset(divmod(i,4) for i in range(12) if mask >> i & 1)
            c = solve(s)
            self.assertTrue(c.verify(s))
            self.assertEqual(len(c.pairs), brute(s))

    def test_negative_symmetric_shuffle(self):
        r = random.Random(414)
        for _ in range(100):
            points = [(r.randrange(-8,8),r.randrange(-8,8)) for _ in range(100)]
            c = solve(points)
            self.assertTrue(c.verify(points))
            self.assertEqual(c,solve(reversed(points*2)))

    def test_holes_and_components(self):
        cells = [(0,0),(1,0),(2,0),(4,0),(5,0),(100,100)]
        c=solve(cells)
        self.assertTrue(c.verify(cells))
        self.assertEqual(len(c.pairs),2)

    def test_bad_certificates(self):
        cells = [(0,i) for i in range(4)]
        c = solve(cells)
        self.assertFalse(Certificate(c.pairs,frozenset((cells[0],cells[3]))).verify(cells))
        self.assertFalse(Certificate(c.pairs[:1]*2,c.cover).verify(cells))
        self.assertFalse(Certificate(((cells[0],cells[3]),(cells[1],cells[2])),c.cover).verify(cells))
        self.assertFalse(Certificate(c.pairs[:1],c.cover).verify(cells))
        self.assertFalse(Certificate(c.pairs,frozenset((cells[0],(0,5)))).verify(cells))

    def test_invalid_input(self):
        for item in [(0.5, 0), (1, True), [1,2], (1,), ""]:
            with self.assertRaises(ValueError):
                solve([item])

    def test_long_strip(self):
        cells=[(0,i) for i in range(5000)]
        self.assertEqual(len(solve(cells).pairs),2500)
