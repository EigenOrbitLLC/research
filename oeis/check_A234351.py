"""Independent brute-force check of OEIS A234351, written separately from the programs that produced the new terms.

A234351(n) = number of ways, up to the 6 symmetries of the triangle (D3), to place 3 indistinguishable points on a
triangular grid of side n so that the three points are not collinear.

Method (different from ours): enumerate every 3-subset of the n(n+1)/2 grid points, drop collinear ones, map each to
a canonical form under the 6 symmetries, and count distinct canonical forms. Pure Python, no dependencies.
Run:  python oeis/check_A234351.py 20     (n up to ~22 runs in under a minute)
"""
import sys
from itertools import combinations

def points(n):
    # barycentric-style lattice coords (i, j, k) with i + j + k = n - 1
    return [(i, j, n - 1 - i - j) for i in range(n) for j in range(n - i)]


def collinear(a, b, c):
    # affine coords (i, j); collinearity is an affine invariant
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) == 0


PERMS = [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]


def canon(tri):
    return min(tuple(sorted(tuple(p[s] for s in perm) for p in tri)) for perm in PERMS)


def a(n):
    seen = set()
    for t in combinations(points(n), 3):
        if not collinear(*t):
            seen.add(canon(t))
    return len(seen)


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    import os
    bfile = {}
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, "b234351.txt"), os.path.join(here, "..", "oeis", "b234351.txt")):
        if os.path.exists(cand):
            for line in open(cand):
                parts = line.split()
                if len(parts) == 2 and not line.startswith("#"):
                    bfile[int(parts[0])] = int(parts[1])
            break
    else:
        print("b234351.txt not found next to this script; printing brute-force values only")
    bad = 0
    for n in range(1, N + 1):
        v = a(n)
        ref = bfile.get(n)
        tag = "published" if n <= 17 else "NEW (ours)"
        if ref is None:
            print(f"n={n:3d}  brute force {v:>10d}   (not in the b-file; its offset is 2)")
            continue
        print(f"n={n:3d}  brute force {v:>10d}   b-file {ref:>10d}   {'MATCH' if v == ref else 'MISMATCH'}  [{tag}]")
        bad += v != ref
    print("ALL MATCH" if not bad else f"{bad} MISMATCH(ES)")
    sys.exit(1 if bad else 0)
