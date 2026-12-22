#!/usr/bin/env python3
"""Ahmed-Schaal lower-bound colouring, constructed and verified independently.
Prepared with AI assistance.

Claim (literature lower bound, restated and re-proved in the report):
for 4 <= s <= t <= u, with M = s*t - t - 1, there is a valid colouring of
[1, M*u - 2] for (s,t,u), so S(3;s,t,u) >= M*u - 1.

Construction (band form; matches the [1,131] (5,5,7) colouring on file
exactly, which is how the pattern was identified, then proved in general):
  colour 3: the middle interval [M, (u-1)*M - 1].
  colours 1/2: the low block [1, M-1] and high block [(u-1)*M, M*u-2],
  each of length M-1, coloured by offset r = 1..M-1 within the block:
      colour 1 if r <= s-2 or r >= (s-1)*(t-1)   (= M-s+2)
      colour 2 otherwise, i.e. s-1 <= r <= (s-1)*(t-1)-1.

This script builds the colouring and checks it with verify.py's exact
bitset-DP verifier (independent of the construction). It does not prove
anything by itself; the proof sketch is in phase0/finite-calibration.md.
"""
import sys
import time

from verify import check_colouring


def lower_colouring(s, t, u):
    M = s * t - t - 1
    N = M * u - 2
    col = [0] * N
    for n in range(1, N + 1):
        if M <= n <= (u - 1) * M - 1:
            col[n - 1] = 3
        else:
            r = n if n < M else n - (u - 1) * M + 1  # offset in block, 1..M-1
            col[n - 1] = 1 if (r <= s - 2 or r >= (s - 1) * (t - 1)) else 2
    return col


if __name__ == "__main__":
    # Reproduce the on-file (5,5,7) [1,131] colouring exactly.
    sys.path.insert(0, ".")
    from verify import read_colouring
    import os
    ref_path = os.environ.get("COLOURING_557_131", "")
    if os.path.exists(ref_path):
        ref = read_colouring(ref_path)
        mine = lower_colouring(5, 5, 7)
        print(f"(5,5,7) construction == on-file [1,131] colouring: {mine == ref}")
        assert mine == ref
    for (s, t, urange) in [(4, 8, range(8, 201)), (5, 6, range(6, 201)),
                           (4, 6, range(6, 60)), (5, 5, range(5, 60))]:
        t0 = time.time()
        for u in urange:
            col = lower_colouring(s, t, u)
            ok, wit = check_colouring(col, s, t, u)
            assert ok, (s, t, u, wit)
        print(f"({s},{t},u) lower colouring VALID for all u in "
              f"[{urange.start},{urange.stop - 1}] "
              f"(N up to {(s*t-t-1)*(urange.stop-1)-2}); {time.time()-t0:.2f}s")
    # Sample sizes for the two target families at calibration-relevant u.
    for (s, t) in [(4, 8), (5, 6)]:
        for u in [8, 12, 20, 35]:
            if u < t:
                continue
            col = lower_colouring(s, t, u)
            ok, _ = check_colouring(col, s, t, u)
            print(f"  ({s},{t},{u}): N={len(col)} (=23u-2), valid={ok}, "
                  f"counts={{1:{col.count(1)},2:{col.count(2)},3:{col.count(3)}}}")
