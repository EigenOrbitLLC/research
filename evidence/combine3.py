"""Session 6: triangular-grid D3 family A234351..A234354 (k=3..6). reduced = (labeled + rot1 + rot2 + 3 reflections)/6.
Labeled: Hardin b-files A194131..A194134 (bfiles/, fetched 2026-11-26); for k=3 also recounted independently (lab3.txt, tri3lab.py).
Fixed counts: outT.log (tri.c, C, gcd line walking) must equal outP.log (trifix.py, Python, cross products).
Known terms n<=17 (OEIS data, Ludwig) must be reproduced. Output: terms3.txt (new terms n>=18)."""
import re
def bfile(fn):
    return {int(p[0]): int(p[1]) for p in (l.split() for l in open(fn)) if len(p) == 2 and not p[0].startswith('#')}
def fixes(fn):
    d = {}
    for l in open(fn):
        g = re.search(r'n=(\d+) k=(\d+) rot=(\d+),(\d+) ref=(\d+),(\d+),(\d+)', l)
        if g: v = list(map(int, g.groups())); d[(v[0], v[1])] = v[2:]
    return d
L = {k: bfile(f'bfiles/b{a}.txt') for k, a in ((3, 194131), (4, 194132), (5, 194133), (6, 194134))}
lab3 = bfile('lab3.txt')
KNOWN = {3: (2, [1,5,22,77,217,530,1149,2288,4231,7400,12322,19725,30486,45768,66917,95669]),
         4: (3, [2,24,153,713,2557,7661,20055,47153,101821,205322,390580,707708,1229969,2060777,3344487]),
         5: (4, [8,140,1290,7374,32477,116420,358112,976063,2425756,5560046,11946923,24274195,46975815,87140153]),
         6: (4, [1,47,1112,11743,82988,433372,1820163,6459496,20287372,57129426,147915285,356109110,804785159,1722171831])}
SEQ = {3: 'A234351', 4: 'A234352', 5: 'A234353', 6: 'A234354'}
T, P = fixes('outT.log'), fixes('outP.log')
out = []; nknown = 0
for k in (3, 4, 5, 6):
    off, known = KNOWN[k]
    for n in sorted(L[k]):
        if n < off or (k == 3 and n > 300): continue
        if k == 3: assert lab3[n] == L[3][n], ('labeled k=3 recount differs', n)
        t, p = T.get((n, k)), P.get((n, k))
        assert t is not None and t == p, (n, k, t, p)
        s = L[k][n] + sum(t)
        assert s % 6 == 0, (n, k)
        v = s // 6
        if n - off < len(known):
            assert v == known[n - off], ('known term not reproduced', k, n, v, known[n - off]); nknown += 1
        else:
            out.append(f"{SEQ[k]} a({n}) = {v}")
open('terms3.txt', 'w').write('\n'.join(out) + '\n')
print(f'reproduced {nknown} known terms; {len(out)} new terms ->terms3.txt')
for k in (3, 4, 5, 6):
    o = [x for x in out if x.startswith(SEQ[k])]; print(SEQ[k], len(o), o[0], '..', o[-1])
