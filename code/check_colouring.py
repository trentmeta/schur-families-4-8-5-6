#!/usr/bin/env python3
"""Independent colouring checker. No shared code with the encoder.

Method: for each colour class S (subset of [1,N]) and parameter k,
compute the set of sums of exactly j elements of S (repetition
allowed) for j=1..k-1 by bitset DP over Python integers, masking to
[0,N]. A monochromatic L(k) solution exists iff some sum of exactly
k-1 elements of S lies in S itself.

Usage:
  check_colouring.py s t u colouring_file   (3-colour; colours 1,2,3)
  check_colouring.py --two s t colouring_file (2-colour; colours 1,2)
Colouring file: digits 1..3, whitespace ignored, position x (1-based)
is the colour of x. Exit 0 iff valid (no forbidden solution).
Prepared with AI assistance.
"""
import sys


def has_solution(S, k, N):
    """True iff k-1 elements of S (repetition allowed) sum to an element of S."""
    if k < 2:
        raise ValueError("k>=2 required")
    bits = 0
    for x in S:
        bits |= 1 << x
    reach = bits  # sums of exactly 1 element
    mask = (1 << (N + 1)) - 1
    for _ in range(2, k):
        nxt = 0
        r = reach
        # OR of reach << x over x in S, via iterating set bits of S-bitset
        s = bits
        while s:
            lsb = s & -s
            x = lsb.bit_length() - 1
            nxt |= r << x
            s ^= lsb
        reach = nxt & mask
    return (reach & bits) != 0


def main(argv):
    two = False
    if argv and argv[0] == "--two":
        two = True
        argv = argv[1:]
    if two:
        s, t, path = int(argv[0]), int(argv[1]), argv[2]
        params = [s, t]
    else:
        s, t, u, path = int(argv[0]), int(argv[1]), int(argv[2]), argv[3]
        params = [s, t, u]
    text = open(path).read()
    colours = [int(ch) for ch in text if ch in "123"]
    N = len(colours)
    if N == 0:
        print("EMPTY colouring")
        return 1
    ok = True
    for i, k in enumerate(params, start=1):
        S = [x for x in range(1, N + 1) if colours[x - 1] == i]
        bad = has_solution(S, k, N)
        print(f"colour {i}: |S|={len(S)} L({k}) solution present: {bad}")
        if bad:
            ok = False
    print(f"N={N} params={params} VALID={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
