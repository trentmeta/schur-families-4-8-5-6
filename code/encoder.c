/* encoder.c -- own implementation from the published symbolic design
 * (jerryj6/book-ramsey-schur SYMBOLIC_DESIGN.md + paper Sec. 3, read
 * 2026-12-22). No code copied. See ../REDUCTION.md for definitions
 * and the soundness proof. Prepared with AI assistance.
 *
 * Modes:
 *   encoder sym     s t B J outfile [--control] [--count-only]
 *   encoder direct  s t u N outfile [--count-only]   (3-colour, [1,N])
 *   encoder direct2 s t N outfile [--count-only]     (2-colour, [1,N])
 * outfile "-" writes CNF to stdout (counts then go to stderr).
 *
 * Symbolic variable numbering (frozen):
 *   E = {(a,b): 0<=a<=M, -B<=b<=B, not(a=0,b<=0), not(a=M,b>=-1)}
 *       (--control: not(a=M,b>=-2) instead, top value Mu-2)
 *   expressions indexed idx=0..|E|-1 in lex order (a asc, then b asc).
 *   col[e][i]   i=1..3 : 1 + idx*3 + (i-1)
 *   R_i[j][e]   i=1 (k=s), i=2 (k=t), j=1..k-1 :
 *               Rbase + (off_i + j-1)*|E| + idx,
 *               Rbase = 1+3|E|, off_1=0, off_2=s-1
 *   P_c[j][x]   c=1..min(B,M), j=0..J :
 *               Pbase + ((c-1)*(J+1)+j)*|E| + idx,
 *               Pbase = Rbase + ((s-1)+(t-1))*|E|
 * Direct variable numbering (frozen):
 *   col[n][i] n=1..N : 1 + (n-1)*C + (i-1), C = #colours (3 or 2)
 *   R_i[j][n] : Rbase + (off_i + j-1)*N + (n-1),
 *               Rbase = 1+C*N, off cumulative over colours of (k_i-1)
 * No symmetry breaking anywhere.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static FILE *out;
static char *obuf;
static size_t olen, ocap;
static long long emitted;

static void oflush(void) {
    if (olen) { fwrite(obuf, 1, olen, out); olen = 0; }
}
static void oputc_(char ch) {
    if (olen == ocap) oflush();
    obuf[olen++] = ch;
}
static void oint(int v) {
    char tmp[16]; int n = 0;
    if (v < 0) { oputc_('-'); v = -v; }
    if (v == 0) tmp[n++] = '0';
    while (v) { tmp[n++] = (char)('0' + v % 10); v /= 10; }
    while (n) oputc_(tmp[--n]);
    oputc_(' ');
}
static void clause2(int a, int b) { oint(a); oint(b); oputc_('0'); oputc_('\n'); emitted++; }
static void clause3(int a, int b, int c) { oint(a); oint(b); oint(c); oputc_('0'); oputc_('\n'); emitted++; }

static int imin(int a, int b) { return a < b ? a : b; }

/* ---------------- symbolic ---------------- */
static int S_, T_, B_, J_, M_, NE, control_;
static int *ea, *eb;      /* expression list */
static int *eidx;         /* (M+1) x (2B+1) index or -1 */
static int CMAX;
static long long pair2;   /* #{(e,f): e+f in E} */
static long long *pair3;  /* per c: #{(x,y): x-(0,c)+y in E} */

static int idxof(int a, int b) {
    if (a < 0 || a > M_ || b < -B_ || b > B_) return -1;
    return eidx[a * (2 * B_ + 1) + (b + B_)];
}
static int colid(int idx, int i) { return 1 + idx * 3 + (i - 1); }
static int rid(int i, int j, int idx) {
    int rbase = 1 + 3 * NE;
    int off = (i == 1) ? 0 : (S_ - 1);
    return rbase + (off + j - 1) * NE + idx;
}
static int pid(int c, int j, int idx) {
    int pbase = 1 + 3 * NE + ((S_ - 1) + (T_ - 1)) * NE;
    return pbase + ((c - 1) * (J_ + 1) + j) * NE + idx;
}

static void build_E(void) {
    eidx = malloc(sizeof(int) * (M_ + 1) * (2 * B_ + 1));
    ea = malloc(sizeof(int) * (M_ + 1) * (2 * B_ + 1));
    eb = malloc(sizeof(int) * (M_ + 1) * (2 * B_ + 1));
    NE = 0;
    for (int a = 0; a <= M_; a++)
        for (int b = -B_; b <= B_; b++) {
            int keep = 1;
            if (a == 0 && b <= 0) keep = 0;
            if (a == M_ && b >= (control_ ? -1 : 0)) keep = 0;
            eidx[a * (2 * B_ + 1) + (b + B_)] = keep ? NE : -1;
            if (keep) { ea[NE] = a; eb[NE] = b; NE++; }
        }
    CMAX = imin(B_, M_);
    pair2 = 0;
    for (int e = 0; e < NE; e++)
        for (int f = 0; f < NE; f++)
            if (idxof(ea[e] + ea[f], eb[e] + eb[f]) >= 0) pair2++;
    pair3 = calloc(CMAX + 1, sizeof(long long));
    for (int c = 1; c <= CMAX; c++) {
        long long cnt = 0;
        for (int x = 0; x < NE; x++)
            for (int y = 0; y < NE; y++)
                if (idxof(ea[x] + ea[y], eb[x] + eb[y] - c) >= 0) cnt++;
        pair3[c] = cnt;
    }
}

static long long sym_vars(void) {
    return 3LL * NE + ((S_ - 1) + (T_ - 1)) * (long long)NE
         + (long long)CMAX * (J_ + 1) * NE;
}
static void sym_counts(long long fam[7]) {
    long long p3 = 0;
    for (int c = 1; c <= CMAX; c++) p3 += pair3[c];
    fam[0] = 4LL * NE;                                   /* exactly-one */
    fam[1] = 2LL * NE;                                   /* R1 */
    fam[2] = ((S_ - 2) + (T_ - 2)) * pair2;              /* R transitions */
    fam[3] = 2LL * NE;                                   /* R forbid */
    fam[4] = CMAX;                                       /* P0 */
    fam[5] = (long long)J_ * p3;                         /* P transitions */
    fam[6] = (long long)CMAX * (J_ + 1) * NE;            /* P forbid */
}

static void emit_sym(void) {
    int ks[2] = {S_, T_};
    for (int e = 0; e < NE; e++) {
        clause3(colid(e,1), colid(e,2), colid(e,3));
        clause2(-colid(e,1), -colid(e,2));
        clause2(-colid(e,1), -colid(e,3));
        clause2(-colid(e,2), -colid(e,3));
    }
    for (int i = 1; i <= 2; i++)
        for (int e = 0; e < NE; e++)
            clause2(-colid(e,i), rid(i,1,e));
    for (int i = 1; i <= 2; i++)
        for (int j = 2; j <= ks[i-1] - 1; j++)
            for (int e = 0; e < NE; e++)
                for (int f = 0; f < NE; f++) {
                    int g = idxof(ea[e]+ea[f], eb[e]+eb[f]);
                    if (g >= 0) clause3(-rid(i,j-1,e), -colid(f,i), rid(i,j,g));
                }
    for (int i = 1; i <= 2; i++)
        for (int e = 0; e < NE; e++)
            clause2(-rid(i,ks[i-1]-1,e), -colid(e,i));
    for (int c = 1; c <= CMAX; c++) {
        int base = idxof(0, c), top = idxof(c, -c);
        if (base < 0 || top < 0) { fprintf(stderr, "P0 expr missing c=%d\n", c); exit(1); }
        clause2(-colid(base,3), pid(c,0,top));
    }
    for (int c = 1; c <= CMAX; c++)
        for (int j = 1; j <= J_; j++)
            for (int x = 0; x < NE; x++)
                for (int y = 0; y < NE; y++) {
                    int z = idxof(ea[x]+ea[y], eb[x]+eb[y]-c);
                    if (z >= 0) clause3(-pid(c,j-1,x), -colid(y,3), pid(c,j,z));
                }
    for (int c = 1; c <= CMAX; c++)
        for (int j = 0; j <= J_; j++)
            for (int x = 0; x < NE; x++)
                clause2(-pid(c,j,x), -colid(x,3));
}

/* ---------------- direct ---------------- */
static int run_direct(int C, int *ks, int N, const char *outfile, int count_only) {
    long long layers = 0;
    for (int i = 0; i < C; i++) layers += ks[i] - 1;
    long long vars = (long long)C * N + layers * N;
    long long pairs = 0; /* #{(m,f)>=1: m+f<=N} */
    for (int m = 1; m <= N; m++) pairs += (N - m > 0) ? (N - m) : 0;
    long long trans_layers = 0;
    for (int i = 0; i < C; i++) trans_layers += ks[i] - 2;
    long long fam_exact = (C == 3) ? 4LL * N : 2LL * N;
    long long clauses = fam_exact + (long long)C * N + trans_layers * pairs
                      + (long long)C * N;
    fprintf(stderr, "direct C=%d N=%d vars=%lld clauses=%lld "
            "(exactly=%lld R1=%lld Rtrans=%lld Rforbid=%lld)\n",
            C, N, vars, clauses, fam_exact, (long long)C * N,
            trans_layers * pairs, (long long)C * N);
    if (count_only) return 0;
    out = !strcmp(outfile, "-") ? stdout : fopen(outfile, "w");
    if (!out) { perror("fopen"); return 1; }
    fprintf(out, "p cnf %lld %lld\n", vars, clauses);
    emitted = 0;
    int rbase = 1 + C * N;
    int off[3] = {0,0,0};
    for (int i = 1; i < C; i++) off[i] = off[i-1] + ks[i-1] - 1;
    #define DCOL(n,i) (1 + ((n)-1)*C + ((i)-1))
    #define DR(i,j,n) (rbase + (off[(i)-1] + (j) - 1)*N + ((n)-1))
    for (int n = 1; n <= N; n++) {
        if (C == 3) {
            clause3(DCOL(n,1), DCOL(n,2), DCOL(n,3));
            clause2(-DCOL(n,1), -DCOL(n,2));
            clause2(-DCOL(n,1), -DCOL(n,3));
            clause2(-DCOL(n,2), -DCOL(n,3));
        } else {
            clause2(DCOL(n,1), DCOL(n,2));
            clause2(-DCOL(n,1), -DCOL(n,2));
        }
    }
    for (int i = 1; i <= C; i++)
        for (int n = 1; n <= N; n++)
            clause2(-DCOL(n,i), DR(i,1,n));
    for (int i = 1; i <= C; i++)
        for (int j = 2; j <= ks[i-1] - 1; j++)
            for (int m = 1; m <= N; m++)
                for (int f = 1; f + m <= N; f++)
                    clause3(-DR(i,j-1,m), -DCOL(f,i), DR(i,j,m+f));
    for (int i = 1; i <= C; i++)
        for (int n = 1; n <= N; n++)
            clause2(-DR(i,ks[i-1]-1,n), -DCOL(n,i));
    oflush();
    if (out != stdout) fclose(out);
    if (emitted != clauses) {
        fprintf(stderr, "EMIT MISMATCH emitted=%lld expected=%lld\n", emitted, clauses);
        return 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    ocap = 1 << 20; obuf = malloc(ocap); olen = 0;
    if (argc < 2) { fprintf(stderr, "usage: see header\n"); return 2; }
    if (!strcmp(argv[1], "sym")) {
        if (argc < 7) { fprintf(stderr, "sym s t B J outfile [--control] [--count-only]\n"); return 2; }
        S_ = atoi(argv[2]); T_ = atoi(argv[3]); B_ = atoi(argv[4]); J_ = atoi(argv[5]);
        const char *outfile = argv[6];
        int count_only = 0; control_ = 0;
        for (int i = 7; i < argc; i++) {
            if (!strcmp(argv[i], "--control")) control_ = 1;
            else if (!strcmp(argv[i], "--count-only")) count_only = 1;
            else { fprintf(stderr, "bad flag %s\n", argv[i]); return 2; }
        }
        M_ = S_ * T_ - T_ - 1;
        build_E();
        long long fam[7]; sym_counts(fam);
        long long clauses = 0; for (int i = 0; i < 7; i++) clauses += fam[i];
        int u0 = B_ + 1;
        if (J_ + 1 > u0) u0 = J_ + 1;
        if (S_ > u0) u0 = S_;
        if (T_ > u0) u0 = T_;
        if (4 > u0) u0 = 4;
        fprintf(stderr, "sym s=%d t=%d B=%d J=%d control=%d M=%d |E|=%d u0=%d "
                "vars=%lld clauses=%lld (exactly=%lld R1=%lld Rtrans=%lld "
                "Rforbid=%lld P0=%lld Ptrans=%lld Pforbid=%lld)\n",
                S_, T_, B_, J_, control_, M_, NE, u0, sym_vars(), clauses,
                fam[0], fam[1], fam[2], fam[3], fam[4], fam[5], fam[6]);
        if (count_only) return 0;
        out = !strcmp(outfile, "-") ? stdout : fopen(outfile, "w");
        if (!out) { perror("fopen"); return 1; }
        fprintf(out, "p cnf %lld %lld\n", sym_vars(), clauses);
        emitted = 0;
        emit_sym();
        oflush();
        if (out != stdout) fclose(out);
        if (emitted != clauses) {
            fprintf(stderr, "EMIT MISMATCH emitted=%lld expected=%lld\n", emitted, clauses);
            return 1;
        }
        return 0;
    }
    if (!strcmp(argv[1], "direct")) {
        if (argc < 7) { fprintf(stderr, "direct s t u N outfile [--count-only]\n"); return 2; }
        int ks[3] = {atoi(argv[2]), atoi(argv[3]), atoi(argv[4])};
        int N = atoi(argv[5]);
        int count_only = (argc > 7 && !strcmp(argv[7], "--count-only"));
        return run_direct(3, ks, N, argv[6], count_only);
    }
    if (!strcmp(argv[1], "direct2")) {
        if (argc < 6) { fprintf(stderr, "direct2 s t N outfile [--count-only]\n"); return 2; }
        int ks[2] = {atoi(argv[2]), atoi(argv[3])};
        int N = atoi(argv[4]);
        int count_only = (argc > 6 && !strcmp(argv[6], "--count-only"));
        return run_direct(2, ks, N, argv[5], count_only);
    }
    fprintf(stderr, "unknown mode %s\n", argv[1]);
    return 2;
}
