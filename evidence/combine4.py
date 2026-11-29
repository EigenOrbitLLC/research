"""Session 7: A234351 a(301..500). reduced = (labeled + rot1 + rot2 + 3 reflections)/6.
Labeled: Hardin b-file A194131 == independent recount lab3.txt (tri3lab.py). Fixed counts: outP3.log (trifix.py) == outQ3.log
(tri3fix.py). Also re-checks outQ.log == outT.log == outP.log for n<=300 (Q's calibration). Output: terms4.txt."""
import re
def bfile(fn):
    return {int(p[0]): int(p[1]) for p in (l.split() for l in open(fn)) if len(p) == 2 and not p[0].startswith('#')}
def fixes(fn):
    d = {}
    for l in open(fn):
        g = re.search(r'n=(\d+) k=3 rot=(\d+),(\d+) ref=(\d+),(\d+),(\d+)', l)
        if g: v = list(map(int, g.groups())); d[v[0]] = v[1:]
    return d
L, lab3 = bfile('bfiles/b194131.txt'), bfile('lab3.txt')
T0, Q0 = fixes('outT.log'), fixes('outQ.log')
P0 = fixes("outP.log"); assert all(T0[n] == Q0[n] == P0[n] for n in range(2, 301)), 'Q calibration failed'
T, Q = fixes("outP3.log"), fixes("outQ3.log")
out = []
for n in range(301, 501):
    assert lab3[n] == L[n], ('labeled recount differs', n)
    assert T[n] == Q[n], (n, T.get(n), Q.get(n))
    s = L[n] + sum(T[n]); assert s % 6 == 0, n
    out.append(f"A234351 a({n}) = {s // 6}")
open('terms4.txt', 'w').write('\n'.join(out) + '\n')
print(len(out), 'new terms ->terms4.txt;', out[0], '..', out[-1])
