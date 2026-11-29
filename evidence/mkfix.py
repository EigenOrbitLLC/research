"""Generate ntfix.c from ntb.c: program B's fixrec/validset/img logic unchanged, dynamic inS, no labeled count."""
src = open('ntb.c').read()
start = src.index('static void img'); end = src.index('/* direct orbit count')
body = src[start:end].replace('static char inS[512];', 'static char *inS;')
pre_start = src.index('static int gcd'); pre_end = src.index('static uint64_t rec(')
hdr = ('/* ntfix: D4 fixed-set counts only, generated from ntb.c by mkfix.py (same fixrec logic), n<=64. Usage: ntfix n k */\n'
       '#include <stdio.h>\n#include <stdlib.h>\n#include <stdint.h>\n#include <string.h>\n'
       'static int n, k, N;\n' + src[pre_start:pre_end])
main = r'''int main(int argc, char **argv) {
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
'''
open('ntfix.c', 'w').write(hdr + body + main)
