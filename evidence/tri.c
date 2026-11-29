/* tri: D3 fixed-set counts for k points, no three collinear, triangular grid of side n (points (a,b), a,b>=0, a+b<=n-1).
   gcd line walking + orbit-forced backtracking (from ntfix.c). Usage: tri n k -> "T n= k= rot=r1,r2 ref=f1,f2,f3" */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int n, k, N, m, *IX, *PA, *PB;
static int gcd(int a, int b) { if (a < 0) a = -a; if (b < 0) b = -b; while (b) { int t = a % b; a = b; b = t; } return a; }
static int inb(int a, int b) { return a >= 0 && b >= 0 && a + b <= m; }
static int id(int a, int b) { return IX[a * n + b]; }
static int linepts(int p, int q, int *out) {
    int ax = PA[p], ay = PB[p], dx = PA[q] - ax, dy = PB[q] - ay, g = gcd(dx, dy), c = 0;
    dx /= g; dy /= g;
    while (inb(ax - dx, ay - dy)) { ax -= dx; ay -= dy; }
    while (inb(ax, ay)) { out[c++] = id(ax, ay); ax += dx; ay += dy; }
    return c;
}
/* g: 1,2 = rotations (a,b,c)->(b,c,a) once/twice; 3,4,5 = swaps ab, ac, bc */
static int timg(int g, int p) {
    int a = PA[p], b = PB[p], c = m - a - b, x, y;
    switch (g) { case 1: x = b; y = c; break; case 2: x = c; y = a; break;
                 case 3: x = b; y = a; break; case 4: x = c; y = b; break; default: x = a; y = c; }
    return id(x, y);
}
static int *buf; static char *inS; static int S[64], sn;
static int validset(void) {
    for (int a = 0; a < sn; a++) for (int b = a + 1; b < sn; b++) {
        int c = linepts(S[a], S[b], buf), cnt = 0;
        for (int i = 0; i < c; i++) cnt += inS[buf[i]];
        if (cnt > 2) return 0;
    }
    return 1;
}
static uint64_t fixrec(int g, int p) {
    if (sn == k) return 1;
    uint64_t t = 0;
    for (int q = p - 1; q >= 0; q--) {
        if (inS[q]) continue;
        int orbit[8], c = 0, r = q, top = 1;
        do { orbit[c++] = r; if (r > q) top = 0; r = timg(g, r); } while (r != q);
        if (!top || sn + c > k) continue;
        for (int i = 0; i < c; i++) { inS[orbit[i]] = 1; S[sn++] = orbit[i]; }
        if (validset()) t += fixrec(g, q);
        sn -= c; for (int i = 0; i < c; i++) inS[orbit[i]] = 0;
    }
    return t;
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); m = n - 1; N = n * (n + 1) / 2;
    IX = malloc(sizeof(int) * n * n); PA = malloc(sizeof(int) * N); PB = malloc(sizeof(int) * N);
    buf = malloc(sizeof(int) * (n + 2)); inS = calloc(N, 1);
    int c = 0;
    for (int a = 0; a < n; a++) for (int b = 0; a + b <= m; b++) { IX[a * n + b] = c; PA[c] = a; PB[c] = b; c++; }
    uint64_t s[5];
    for (int g = 1; g <= 5; g++) { sn = 0; memset(inS, 0, N); s[g - 1] = fixrec(g, N); }
    printf("T n=%d k=%d rot=%llu,%llu ref=%llu,%llu,%llu\n", n, k, (unsigned long long)s[0], (unsigned long long)s[1],
           (unsigned long long)s[2], (unsigned long long)s[3], (unsigned long long)s[4]);
    return 0;
}
