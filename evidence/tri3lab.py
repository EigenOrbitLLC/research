"""Independent labeled count for k=3 on the triangular grid of side n: C(N,3) minus collinear triples,
where collinear triples = sum over unordered pairs {p,q} of (lattice points strictly between) = gcd(d)-1.
Pairs with difference d counted in closed form. Usage: py -3 tri3lab.py NMAX -> lines 'n value'."""
import sys
from math import gcd, comb
def T(r): return (r + 1) * (r + 2) // 2 if r >= 0 else 0
def lab(n):
    m = n - 1; N = T(m); col = 0
    for dx in range(-m, m + 1):
        for dy in range(-m, m + 1):
            if (dx, dy) <= (0, 0): continue  # one of +-d
            g = gcd(dx, dy)
            if g < 2: continue
            col += T(m - max(0, dx + dy) - max(0, -dx) - max(0, -dy)) * (g - 1)
    return comb(N, 3) - col
for n in range(1, int(sys.argv[1]) + 1): print(n, lab(n))
