"""Session 5 extension: A235455 a(23..55) and A235456 a(23..24).
reduced = (labeled + 7 D4 fixed counts)/8. Labeled: OEIS b-files bfiles/b175383.txt (k=4, Hardin, to n=55) and
bfiles/b194190.txt (k=5, to n=24), fetched 2026-11-26. Fixed counts: outB_fix2.log (ntfix.c, C, gcd line walking)
must equal outC2.log (fixpy.py, Python, cross products). Also checks the b-files against combine.py's n=15..22 values."""
import re, subprocess
import combine  # noqa: F401  (re-runs the session-4 asserts; prints its 23 terms)

def bfile(fn):
    d = {}
    for line in open(fn):
        p = line.split()
        if len(p) == 2 and not line.startswith('#'):
            d[int(p[0])] = int(p[1])
    return d

def fixes(fn):
    d = {}
    for line in open(fn):
        m = re.search(r'n=(\d+) k=(\d+) .*fix\(sorted\)=([\d,]+)', line)
        if m: d[(int(m[1]), int(m[2]))] = list(map(int, m[3].split(',')))
    return d

L = {4: bfile('bfiles/b175383.txt'), 5: bfile('bfiles/b194190.txt')}
for k in (4, 5):
    for n, v in combine.L[k].items():
        assert L[k][n] == v, ('b-file disagrees with session-4 value', k, n)
B, C = fixes('outB_fix2.log'), fixes('outC2.log')
seq = {4: 'A235455', 5: 'A235456'}
print('--- session 5')
for k, ns in ((4, range(23, 56)), (5, range(23, 25))):
    for n in ns:
        b, c = B.get((n, k)), C.get((n, k))
        assert b is not None and b == c, (n, k, b, c)
        s = L[k][n] + sum(c)
        assert s % 8 == 0, (n, k, s % 8)
        print(f"{seq[k]} a({n}) = {s // 8}")
