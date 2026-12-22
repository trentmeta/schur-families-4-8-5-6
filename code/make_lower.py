#!/usr/bin/env python3
"""Build the lower-bound colouring of [1,Mu-2] from a 2-colouring chi2
of [1,M-1] (construction in REDUCTION.md Sec. 1), or extract chi2 from
a CaDiCaL model of a direct2 CNF.

Usage:
  make_lower.py extract model_file N outfile
      model_file: solver stdout containing 'v ...' lines; direct2
      numbering col[n][1]=1+(n-1)*2, col[n][2]=2+(n-1)*2.
  make_lower.py build chi2_file s t u outfile
      writes colouring of [1,Mu-2], M=st-t-1.
Prepared with AI assistance.
"""
import sys


def read_colours(path):
    return [int(ch) for ch in open(path).read() if ch in "123"]


def extract(model_path, N, out_path):
    assign = {}
    for line in open(model_path):
        if line.startswith("v "):
            for tok in line[2:].split():
                v = int(tok)
                if v != 0:
                    assign[abs(v)] = v > 0
    colours = []
    for n in range(1, N + 1):
        c1 = assign.get(1 + (n - 1) * 2)
        c2 = assign.get(2 + (n - 1) * 2)
        if c1 is None or c2 is None or c1 == c2:
            raise SystemExit(f"model incomplete/inconsistent at n={n}")
        colours.append(1 if c1 else 2)
    open(out_path, "w").write("".join(map(str, colours)) + "\n")
    print(f"chi2 N={N}: {''.join(map(str, colours))}")


def build(chi2_path, s, t, u, out_path):
    chi2 = read_colours(chi2_path)
    M = s * t - t - 1
    if len(chi2) != M - 1:
        raise SystemExit(f"chi2 length {len(chi2)} != M-1={M-1}")
    N = M * u - 2
    colours = []
    for x in range(1, N + 1):
        if x <= M - 1:
            colours.append(chi2[x - 1])
        elif x <= (u - 1) * M - 1:
            colours.append(3)
        else:
            colours.append(chi2[x - (u - 1) * M + 1 - 1])
    open(out_path, "w").write("".join(map(str, colours)) + "\n")
    counts = {i: colours.count(i) for i in (1, 2, 3)}
    print(f"lower colouring s={s} t={t} u={u} M={M} N={N} counts={counts}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "extract":
        extract(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    elif cmd == "build":
        build(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]),
              int(sys.argv[5]), sys.argv[6])
    else:
        raise SystemExit(f"unknown command {cmd}")
