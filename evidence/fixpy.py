"""Program C (Python, exact ints): D4 fixed-set counts for k points, no three collinear, n x n grid.
Usage: py -3 fixpy.py n k  -> prints the 7 non-identity fixed counts sorted, and their sum."""
import sys

def main():
    n, k = int(sys.argv[1]), int(sys.argv[2])
    m = n - 1
    maps = [
        lambda x, y: (m - y, x), lambda x, y: (m - x, m - y), lambda x, y: (y, m - x),
        lambda x, y: (m - x, y), lambda x, y: (x, m - y), lambda x, y: (y, x), lambda x, y: (m - y, m - x),
    ]
    res = []
    for f in maps:
        seen, orbits = set(), []
        for x in range(n):
            for y in range(n):
                if (x, y) in seen:
                    continue
                o, p = [], (x, y)
                while p not in o:
                    o.append(p); p = f(*p)
                seen.update(o); orbits.append(o)
        orbits = [o for o in orbits if len(o) <= k]
        cnt = 0
        def ok(pts, new):
            # every triple containing at least one new point
            allp = pts + new
            L = len(pts)
            for c in range(L, len(allp)):
                cx, cy = allp[c]
                for a in range(c):
                    ax, ay = allp[a]
                    for b in range(a + 1, c):
                        bx, by = allp[b]
                        if (bx - ax) * (cy - ay) == (by - ay) * (cx - ax):
                            return False
            return True
        def rec(i, pts):
            nonlocal cnt
            if len(pts) == k:
                cnt += 1; return
            for j in range(i, len(orbits)):
                o = orbits[j]
                if len(pts) + len(o) <= k and ok(pts, o):
                    rec(j + 1, pts + o)
        rec(0, [])
        res.append(cnt)
    print(f"C n={n} k={k} fix(sorted)={','.join(map(str, sorted(res)))} fixsum={sum(res)}")

main()
