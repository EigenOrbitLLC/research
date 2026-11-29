"""s9: A235458 a(16). Asserts A==B labeled at n=15,16 (k=7), n=15 == Hardin A194192(15),
B fixed counts == fixpy.py (outC.log) at n=16, divisibility by 8. Prints the reduced term."""
import re
def lab(fn, tag=''):
    d = {}
    for line in open(fn):
        m = re.match(tag + r'n=(\d+) k=7 labeled=(\d+) fix(?:\(sorted\))?=([\d,]+)', line.strip())
        if m: d[int(m[1])] = (int(m[2]), sorted(map(int, m[3].split(','))))
    return d
A, B = lab('outA_k7.log'), lab('outB_k7.log', 'B ')
for n in (15, 16):
    assert A[n][0] == B[n][0], (n, A[n], B[n])
    assert A[n][1] == B[n][1], (n, A[n], B[n])
assert A[15][0] == 3109294280324, A[15]
c = [l for l in open('outC.log') if l.startswith('C n=16 k=7 ')][0]
cf = sorted(map(int, re.search(r'fix\(sorted\)=([\d,]+)', c)[1].split(',')))
assert cf == B[16][1], (cf, B[16][1])
s = A[16][0] + sum(cf)
assert s % 8 == 0
r15 = (A[15][0] + sum(A[15][1])) // 8
assert r15 == 388662679693, r15  # terms.txt A235458 a(15), s4
print('check n=15 reduced', r15)
print('A194192(16) labeled =', A[16][0])
print('A235458 a(16) =', s // 8)
