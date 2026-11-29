/* Program B (independent of nta.c): same counts, different method.
   - collinearity from gcd line-walking (no cross products), points chosen in DECREASING index order;
   - D4 fixed-set counts by orbit-forced recursion with a line-occupancy check;
   - optional direct orbit count (canonical-form leaves) for small n: ntb n k threads canon
   Usage: ntb n k [threads] [canon] */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <omp.h>

#define W 8
typedef struct { uint64_t w[W]; } mask;
static int n, k, N;
static mask *BL;        /* BL[a*N+b], a>b: points r<b on line ab */
static mask BELOW[512];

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

static uint64_t rec(int depth, const mask *avail, int *ch) {
    if (depth == k - 1) {
        uint64_t c = 0;
        for (int i = 0; i < W; i++) c += __builtin_popcountll(avail->w[i]);
        return c;
    }
    uint64_t t = 0;
    for (int wi = W - 1; wi >= 0; wi--) {
        uint64_t b = avail->w[wi];
        while (b) {
            int hb = 63 - __builtin_clzll(b); b &= ~(1ULL << hb);
            int q = wi * 64 + hb;
            mask na;
            for (int i = 0; i < W; i++) na.w[i] = avail->w[i] & BELOW[q].w[i];
            for (int j = 0; j < depth; j++) {
                const mask *m = &BL[ch[j] * N + q];
                for (int i = 0; i < W; i++) na.w[i] &= ~m->w[i];
            }
            ch[depth] = q;
            t += rec(depth + 1, &na, ch);
        }
    }
    return t;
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
static char inS[512]; static int S[64], sn;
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

/* direct orbit count: enumerate all valid sets, count canonical ones (lexicographically max sorted-desc image) */
static int cmpd(const void *a, const void *b) { return *(int *)b - *(int *)a; }
static uint64_t canonrec(int depth, int p) {
    if (depth == k) {
        for (int g = 1; g < 8; g++) {
            int t[64]; for (int i = 0; i < k; i++) t[i] = timg(g, S[i]);
            qsort(t, k, sizeof(int), cmpd);
            for (int i = 0; i < k; i++) { if (t[i] > S[i]) return 0; if (t[i] < S[i]) break; }
        }
        return 1;
    }
    uint64_t c = 0;
    for (int q = p - 1; q >= 0; q--) {
        S[depth] = q; inS[q] = 1;
        if (validset(S, depth + 1, inS)) c += canonrec(depth + 1, q);
        inS[q] = 0;
    }
    return c;
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); N = n * n;
    if (argc > 3) omp_set_num_threads(atoi(argv[3]));
    int canon = argc > 4;
    BL = calloc((size_t)N * N, sizeof(mask));
    for (int q = 0; q < N; q++) for (int r = 0; r < q; r++) BELOW[q].w[r / 64] |= 1ULL << (r % 64);
    int buf[64];
    for (int a = 0; a < N; a++) for (int b = 0; b < a; b++) {
        int c = linepts(a, b, buf);
        for (int i = 0; i < c; i++) if (buf[i] < b) BL[a * N + b].w[buf[i] / 64] |= 1ULL << (buf[i] % 64);
    }
    uint64_t lab = 0;
    int NP = getenv("FIXONLY") ? 0 : N * N;
    #pragma omp parallel for schedule(dynamic, 1) reduction(+:lab)
    for (int pr = 0; pr < NP; pr++) {
        int a = N - 1 - pr / N, b = pr % N;   /* a large first */
        if (b >= a) continue;
        mask m;
        for (int i = 0; i < W; i++) m.w[i] = BELOW[b].w[i] & ~BL[a * N + b].w[i];
        int ch[32] = {a, b};
        lab += rec(2, &m, ch);
    }
    uint64_t fx[8], sum = lab; fx[0] = lab;
    for (int g = 1; g < 8; g++) { sn = 0; memset(inS, 0, sizeof inS); fx[g] = fixrec(g, N); sum += fx[g]; }
    printf("B n=%d k=%d labeled=%llu fix(sorted)=", n, k, (unsigned long long)lab);
    /* group-element order differs from A; print sorted for comparison */
    uint64_t s[7]; for (int g = 1; g < 8; g++) s[g - 1] = fx[g];
    for (int i = 0; i < 7; i++) for (int j = i + 1; j < 7; j++) if (s[j] < s[i]) { uint64_t t = s[i]; s[i] = s[j]; s[j] = t; }
    for (int i = 0; i < 7; i++) printf("%llu%s", (unsigned long long)s[i], i < 6 ? "," : "");
    printf(" sum%%8=%llu reduced=%llu", (unsigned long long)(sum % 8), (unsigned long long)(sum / 8));
    if (canon) { memset(inS, 0, sizeof inS); printf(" direct_orbits=%llu", (unsigned long long)canonrec(0, N)); }
    printf("\n");
    return 0;
}
