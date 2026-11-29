"""Program Q (Python, exact ints): independent D3 fixed-set counts for k=3, triangular grid of side n, by orbit geometry.
Rotation-fixed 3-sets = rotation orbits of size 3 (an equilateral triangle, never collinear).
Reflection-fixed 3-sets = one swapped pair {p, s(p)} plus one axis point x (3 axis points are collinear), minus the cases
where x lies on the segment p-s(p), i.e. x is the midpoint (checked by cross product, not assumed).
Usage: py -3 tri3fix.py N1 N2 -> 'Q n= k=3 rot=r1,r2 ref=f1,f2,f3' for n in N1..N2."""
import sys
def counts(n):
    m = n - 1
    pts = [(a, b, m - a - b) for a in range(n) for b in range(n - a)]
    perms = [(1, 2, 0), (2, 0, 1), (1, 0, 2), (2, 1, 0), (0, 2, 1)]
    res = []
    for gi, pm in enumerate(perms):
        f = lambda p: (p[pm[0]], p[pm[1]], p[pm[2]])
        if gi < 2:
            res.append(sum(1 for p in pts if f(p) != p) // 3)
            continue
        axis = [p for p in pts if f(p) == p]
        pairs = [p for p in pts if f(p) != p and p < f(p)]
        axset = set(axis); bad = 0
        for p in pairs:
            q = f(p)
            s = tuple(p[i] + q[i] for i in range(3))
            if all(v % 2 == 0 for v in s):
                x = tuple(v // 2 for v in s)
                if x in axset:  # confirm collinearity exactly
                    (px, py), (qx, qy), (xx, xy) = p[:2], q[:2], x[:2]
                    assert (qx - px) * (xy - py) == (qy - py) * (xx - px)
                    bad += 1
        res.append(len(pairs) * len(axis) - bad)
    return res
for n in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    r = counts(n); print(f"Q n={n} k=3 rot={r[0]},{r[1]} ref={r[2]},{r[3]},{r[4]}")
