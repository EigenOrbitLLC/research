/* ntfix: D4 fixed-set counts only, generated from ntb.c by mkfix.py (same fixrec logic), n<=64. Usage: ntfix n k */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int n, k, N;
static int gcd(int a, int b) { if (a < 0) a = -a; if (b < 0) b = -b; while (b) { int t = a % b; a = b; b = t; } return a; }
static int inb(int x, int y) { return x >= 0 && y >= 0 && x < n && y < n; }

/* walk the full line through points a,b; call f on each lattice point */
static int linepts(int a, int b, int *out) {
    int ax = a % n, ay = a / n, bx = b % n, by = b / n;
    int dx = bx - ax, dy = by - ay, g = gcd(dx, dy); dx /= g; dy /= g;
    int x = ax, y = ay, c = 0;
    while (inb(x - dx, y - dy)) { x -= dx; y -= dy; }
    while (inb(x, y)) { out[c++] = y * n + x; x += dx; y += dy; }
    return c;
}

static void img(int g, int x, int y, int *X, int *Y) {
    int m = n - 1;
    /* D4 as composition of optional transpose then rotation by g%4 quarter turns */
    if (g >= 4) { int t = x; x = y; y = t; }
    for (int r = 0; r < (g & 3); r++) { int t = x; x = m - y; y = t; }
    *X = x; *Y = y;
}
static int timg(int g, int p) { int X, Y; img(g, p % n, p / n, &X, &Y); return Y * n + X; }

/* valid: no line through two chosen points holds a third (occupancy count) */
static int validset(const int *s, int m, const char *in) {
    int buf[64];
    for (int a = 0; a < m; a++) for (int b = a + 1; b < m; b++) {
        int c = linepts(s[a], s[b], buf), cnt = 0;
        for (int i = 0; i < c; i++) cnt += in[buf[i]];
        if (cnt > 2) return 0;
    }
    return 1;
}
static char *inS; static int S[64], sn;
static uint64_t fixrec(int g, int p) {
    if (sn == k) return 1;
    uint64_t t = 0;
    for (int q = p - 1; q >= 0; q--) {
        if (inS[q]) continue;
        /* only the largest point of each orbit starts it */
        int orbit[8], c = 0, r = q, top = 1;
        do { orbit[c++] = r; if (r > q) top = 0; r = timg(g, r); } while (r != q);
        if (!top || sn + c > k) continue;
        for (int i = 0; i < c; i++) { inS[orbit[i]] = 1; S[sn++] = orbit[i]; }
        if (validset(S, sn, inS)) t += fixrec(g, q);
        sn -= c; for (int i = 0; i < c; i++) inS[orbit[i]] = 0;
    }
    return t;
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); N = n * n;
    if (n > 64) return 1;
    inS = calloc(N, 1);
    uint64_t s[7];
    for (int g = 1; g < 8; g++) { sn = 0; memset(inS, 0, N); s[g - 1] = fixrec(g, N); }
    for (int i = 0; i < 7; i++) for (int j = i + 1; j < 7; j++) if (s[j] < s[i]) { uint64_t t = s[i]; s[i] = s[j]; s[j] = t; }
    printf("B n=%d k=%d fix(sorted)=", n, k);
    for (int i = 0; i < 7; i++) printf("%llu%s", (unsigned long long)s[i], i < 6 ? "," : "");
    printf("\n");
    return 0;
}
