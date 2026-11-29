/* Program A: count k-subsets of the n x n grid with no three collinear.
   Labeled count via line-mask bitset backtracking (popcount at the last level),
   then Burnside over D4 to get the number of inequivalent sets (mod D4).
   Usage: nta n k [threads]   Output: labeled, fix counts, reduced. Exact integer arithmetic only. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <omp.h>

#define W 8                 /* 512 bits: n <= 22 */
typedef struct { uint64_t w[W]; } mask;

static int n, k, N;
static mask *LM;            /* LM[p*N+q], p<q: points r>q on line pq */
static mask ABOVE[512];     /* ABOVE[q]: bits r>q */

static inline int coll(int a, int b, int c) {
    long ax = a % n, ay = a / n, bx = b % n, by = b / n, cx = c % n, cy = c / n;
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) == 0;
}

static uint64_t rec(int depth, int last, const mask *avail, const int *chosen) {
    /* depth = number chosen so far (>=2), avail = allowed points > last */
    if (depth == k - 1) {
        uint64_t c = 0;
        for (int i = 0; i < W; i++) c += __builtin_popcountll(avail->w[i]);
        return c;
    }
    uint64_t total = 0;
    int ch[32]; memcpy(ch, chosen, depth * sizeof(int));
    for (int wi = 0; wi < W; wi++) {
        uint64_t b = avail->w[wi];
        while (b) {
            int q = wi * 64 + __builtin_ctzll(b); b &= b - 1;
            mask na;
            for (int i = 0; i < W; i++) na.w[i] = avail->w[i] & ABOVE[q].w[i];
            for (int j = 0; j < depth; j++) {
                const mask *m = &LM[ch[j] * N + q];
                for (int i = 0; i < W; i++) na.w[i] &= ~m->w[i];
            }
            ch[depth] = q;
            total += rec(depth + 1, q, &na, ch);
        }
    }
    return total;
}

/* Burnside: count valid k-subsets fixed by transform g (union of orbits). */
static int tr(int g, int p) {
    int x = p % n, y = p / n, m = n - 1, X, Y;
    switch (g) {
    case 0: X = x; Y = y; break;
    case 1: X = m - y; Y = x; break;       /* rot 90 */
    case 2: X = m - x; Y = m - y; break;   /* rot 180 */
    case 3: X = y; Y = m - x; break;       /* rot 270 */
    case 4: X = m - x; Y = y; break;       /* mirror x */
    case 5: X = x; Y = m - y; break;       /* mirror y */
    case 6: X = y; Y = x; break;           /* diag */
    default: X = m - y; Y = m - x; break;  /* antidiag */
    }
    return Y * n + X;
}
static int norb, orb[512][4], osz[512];
static int sel[64], nsel;
static uint64_t fixrec(int start, int size) {
    if (size == k) return 1;
    uint64_t t = 0;
    for (int o = start; o < norb; o++) {
        if (size + osz[o] > k) continue;
        int ok = 1;
        /* new points vs all pairs among (existing + new) involving a new point */
        int base = nsel;
        for (int i = 0; i < osz[o]; i++) sel[nsel++] = orb[o][i];
        for (int a = 0; a < nsel && ok; a++)
            for (int b = a + 1; b < nsel && ok; b++)
                for (int c = (b + 1 > base ? b + 1 : base); c < nsel && ok; c++)
                    if (coll(sel[a], sel[b], sel[c])) ok = 0;
        if (ok) t += fixrec(o + 1, size + osz[o]);
        nsel = base;
    }
    return t;
}
static uint64_t fixcount(int g) {
    int seen[512] = {0}; norb = 0;
    for (int p = 0; p < N; p++) if (!seen[p]) {
        int c = 0, q = p;
        do { seen[q] = 1; orb[norb][c++] = q; q = tr(g, q); } while (q != p);
        osz[norb++] = c;
    }
    nsel = 0;
    return fixrec(0, 0);
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); N = n * n;
    if (argc > 3) omp_set_num_threads(atoi(argv[3]));
    if (N > 64 * W || k < 3) { fprintf(stderr, "bad n/k\n"); return 1; }
    LM = calloc((size_t)N * N, sizeof(mask));
    for (int q = 0; q < N; q++) for (int r = q + 1; r < N; r++) ABOVE[q].w[r / 64] |= 1ULL << (r % 64);
    for (int p = 0; p < N; p++) for (int q = p + 1; q < N; q++)
        for (int r = q + 1; r < N; r++) if (coll(p, q, r)) LM[p * N + q].w[r / 64] |= 1ULL << (r % 64);
    uint64_t labeled = 0;
    int NP = getenv("FIXONLY") ? 0 : N * N;
    #pragma omp parallel for schedule(dynamic, 1) reduction(+:labeled)
    for (int pr = 0; pr < NP; pr++) {
        int p = pr / N, q = pr % N;
        if (q <= p) continue;
        mask a;
        for (int i = 0; i < W; i++) a.w[i] = ABOVE[q].w[i] & ~LM[p * N + q].w[i];
        int ch[2] = {p, q};
        labeled += rec(2, q, &a, ch);
    }
    uint64_t fx[8], sum = 0;
    fx[0] = labeled;
    for (int g = 1; g < 8; g++) fx[g] = fixcount(g);
    for (int g = 0; g < 8; g++) sum += fx[g];
    printf("n=%d k=%d labeled=%llu fix=", n, k, (unsigned long long)labeled);
    for (int g = 1; g < 8; g++) printf("%llu%s", (unsigned long long)fx[g], g < 7 ? "," : "");
    printf(" sum%%8=%llu reduced=%llu\n", (unsigned long long)(sum % 8), (unsigned long long)(sum / 8));
    return 0;
}
