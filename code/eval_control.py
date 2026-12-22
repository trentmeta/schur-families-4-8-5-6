#!/usr/bin/env python3
"""Evaluate a symbolic CONTROL CNF under the semantic assignment from
the soundness proof (REDUCTION.md Sec. 2), induced by the lower-bound
colouring at a chosen U >= u0. Every clause must be satisfied; a
single falsified clause would refute the encoder or the proof.

Assignment: col[e][i] iff chi(e(U))=i; R_i[j][e] iff e(U) is a sum of
j colour-i values in [1,MU-2]; P_c[j][x] iff chi(c)=3 and
x(U)=(U-1-j)c + sum of j colour-3 values. Sumsets by bitset DP
(independent of encoder logic; only the frozen variable numbering
and expression set are shared, as documented).

Usage: eval_control.py s t B J U chi2_file control.cnf
Prepared with AI assistance.
"""
import sys


def main():
    s, t, B, J, U = map(int, sys.argv[1:6])
    chi2 = [int(ch) for ch in open(sys.argv[6]).read() if ch in "123"]
    cnf_path = sys.argv[7]
    M = s * t - t - 1
    assert len(chi2) == M - 1
    N = M * U - 2
    chi = [0] * (N + 1)
    for x in range(1, N + 1):
        if x <= M - 1:
            chi[x] = chi2[x - 1]
        elif x <= (U - 1) * M - 1:
            chi[x] = 3
        else:
            chi[x] = chi2[x - (U - 1) * M + 1 - 1]
    # colour classes and j-fold sumsets (bitsets, sums capped at MU)
    cap = M * U
    mask = (1 << (cap + 1)) - 1
    sumsets = {}  # (colour, j) -> int bitset
    for i in (1, 2, 3):
        bits = 0
        for x in range(1, N + 1):
            if chi[x] == i:
                bits |= 1 << x
        sumsets[(i, 0)] = 1  # empty sum = 0
        reach = bits
        sumsets[(i, 1)] = reach
        maxj = max(s, t, J)
        for j in range(2, maxj + 1):
            nxt = 0
            b = bits
            while b:
                lsb = b & -b
                nxt |= reach << (lsb.bit_length() - 1)
                b ^= lsb
            reach = nxt & mask
            sumsets[(i, j)] = reach
    # expressions, control variant
    E = []
    for a in range(M + 1):
        for b in range(-B, B + 1):
            if a == 0 and b <= 0:
                continue
            if a == M and b >= -1:
                continue
            E.append((a, b))
    NE = len(E)
    CMAX = min(B, M)
    nvars = 3 * NE + ((s - 1) + (t - 1)) * NE + CMAX * (J + 1) * NE
    assign = [False] * (nvars + 1)
    for idx, (a, b) in enumerate(E):
        v = a * U + b
        assert 1 <= v <= N, (a, b, v)
        for i in (1, 2, 3):
            assign[1 + idx * 3 + (i - 1)] = (chi[v] == i)
    rbase = 1 + 3 * NE
    for i, k in ((1, s), (2, t)):
        off = 0 if i == 1 else s - 1
        for j in range(1, k):
            ss = sumsets[(i, j)]
            for idx, (a, b) in enumerate(E):
                assign[rbase + (off + j - 1) * NE + idx] = bool((ss >> (a * U + b)) & 1)
    pbase = rbase + ((s - 1) + (t - 1)) * NE
    ss3 = [sumsets[(3, j)] for j in range(J + 1)]
    for c in range(1, CMAX + 1):
        c_ok = chi[c] == 3
        for j in range(J + 1):
            ss = ss3[j]
            base = (U - 1 - j) * c
            for idx, (a, b) in enumerate(E):
                rest = a * U + b - base
                assign[pbase + ((c - 1) * (J + 1) + j) * NE + idx] = \
                    c_ok and rest >= 0 and bool((ss >> rest) & 1)
    # stream CNF, evaluate
    nclauses = 0
    falsified = 0
    with open(cnf_path) as f:
        for line in f:
            if line.startswith(("p", "c")):
                continue
            lits = [int(tok) for tok in line.split()]
            if not lits:
                continue
            assert lits[-1] == 0
            nclauses += 1
            if not any(assign[abs(l)] == (l > 0) for l in lits[:-1]):
                falsified += 1
                if falsified <= 5:
                    print(f"FALSIFIED clause {nclauses}: {line.strip()}")
    print(f"control eval s={s} t={t} B={B} J={J} U={U} vars={nvars} "
          f"clauses={nclauses} falsified={falsified}")
    return 0 if falsified == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
