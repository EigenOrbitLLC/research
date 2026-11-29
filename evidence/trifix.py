"""Program P (Python, exact ints, cross products): D3 fixed-set counts, k points, no three collinear, triangular grid side n.
Points are barycentric (a,b,c), a+b+c=n-1; group acts by permuting coordinates. Usage: py -3 trifix.py n k"""
import sys

def main():
    n, k = int(sys.argv[1]), int(sys.argv[2])
    m = n - 1
    pts = [(a, b, m - a - b) for a in range(n) for b in range(n - a)]
    perms = {'r1': (1, 2, 0), 'r2': (2, 0, 1), 'sab': (1, 0, 2), 'sac': (2, 1, 0), 'sbc': (0, 2, 1)}
    out = {}
    for name, pm in perms.items():
        f = lambda p: (p[pm[0]], p[pm[1]], p[pm[2]])
        seen, orbits = set(), []
        for p in pts:
            if p in seen: continue
            o, q = [], p
            while q not in o:
                o.append(q); q = f(q)
            seen.update(o)
            if len(o) <= k: orbits.append([(x[0], x[1]) for x in o])
        cnt = 0
        def ok(cur, new):
            allp = cur + new
            for c in range(len(cur), len(allp)):
                cx, cy = allp[c]
                for a in range(c):
                    ax, ay = allp[a]
                    for b in range(a + 1, c):
                        bx, by = allp[b]
                        if (bx - ax) * (cy - ay) == (by - ay) * (cx - ax):
                            return False
            return True
        def rec(i, cur):
            nonlocal cnt
            if len(cur) == k:
                cnt += 1; return
            for j in range(i, len(orbits)):
                o = orbits[j]
                if len(cur) + len(o) <= k and ok(cur, o):
                    rec(j + 1, cur + o)
        rec(0, [])
        out[name] = cnt
    print(f"P n={n} k={k} rot={out['r1']},{out['r2']} ref={out['sab']},{out['sac']},{out['sbc']}")

main()
