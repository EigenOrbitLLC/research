"""Reduced (mod D4) term = (labeled + sum of 7 non-identity fixed counts)/8, exact.
Labeled from OEIS b-files (A175383 k=4, A194190 k=5, A194191 k=6, A194192 k=7), fetched 2026-11-25.
Fixed counts: must agree between outB_fix.log (C, ntb.c) and outC.log (Python fixpy.py)."""
import re
L = {4: {15:97777392,16:165310348,17:270478344,18:430196181,19:666685134,20:1010083690,21:1498720098,22:2182544223},
     5: {15:3945470564,16:7669533756,17:14291010972,18:25694009628,19:44662697948,20:75451394832,21:124066723008,22:199190308172},
     6: {15:124422857864,16:279767468172,17:596674510744,18:1218556387684,19:2385034544810,20:4509309201242},
     7: {15:3109294280324}}
def fixes(fn):
    d = {}
    for line in open(fn):
        m = re.search(r'n=(\d+) k=(\d+) .*fix\(sorted\)=([\d,]+)', line)
        if m: d[(int(m[1]), int(m[2]))] = list(map(int, m[3].split(',')))
    return d
B, C = fixes('outB_fix.log'), fixes('outC.log')
seq = {4:'A235455',5:'A235456',6:'A235457',7:'A235458'}
for k in sorted(L):
    for n in sorted(L[k]):
        b, c = B.get((n,k)), C.get((n,k))
        assert b is not None and b == c, (n, k, b, c)
        s = L[k][n] + sum(c)
        assert s % 8 == 0, (n, k, s % 8)
        print(f"{seq[k]} a({n}) = {s//8}")
