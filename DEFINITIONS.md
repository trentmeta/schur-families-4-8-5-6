# Definitions — Ahmed–Schaal families (4,8) and (5,6)

Prepared with AI assistance. Date: 2026-12-22. No prior claim found
as of 2026-12-22; priority uncertain, no novelty or "first" claim.

Encoding design source: jerryj6/book-ramsey-schur, README,
`sat/schur/SYMBOLIC_DESIGN.md`, and `paper/Schur_AhmedSchaal.tex`,
read directly 2026-12-22. The encoder in `code/` is written from
that published design; no code was copied. One typo noted in the
design note's run list: it prints M=24 for (5,6); the formula
M=st−t−1 gives 23, and 23 is used everywhere here.

## Definitions

- L(k): equation x1 + x2 + ... + x_{k-1} = x_k, all xi positive
  integers, repetitions allowed (xi need not be distinct).
- A monochromatic L(k) solution in colour i is a solution with every
  xi (including x_k) coloured i, all values in the coloured interval.
- S(3;s,t,u) = least N such that every 3-colouring of [1,N] contains
  a monochromatic L(s) in colour 1, L(t) in colour 2, or L(u) in
  colour 3. Colours are labelled: colour 1 -> L(s), colour 2 -> L(t),
  colour 3 -> L(u).
- Ahmed–Schaal Conjecture 2 (4<=s<=t<=u): S(3;s,t,u) = stu − tu − u − 1
  = Mu − 1 where M = st − t − 1.
- Claimed families: (s,t)=(4,8), u>=8, and (s,t)=(5,6), u>=6. Both
  have M=23, so each claim is S(3;s,t,u) = 23u − 1 for every u >= t.
- Lower bound S(3;s,t,u) >= Mu−1: explicit construction proved in
  REDUCTION.md Section 1, so no part of it is taken on trust.
- Upper bound is the computational part: symbolic formula F(s,t,40,2)
  UNSAT covering u >= 41, plus one direct CNF per finite u <= 40.
  See REDUCTION.md for the exact encoding and soundness proof.

## Labels that travel with the result

- UNSAT of F(s,t,40,2) + UNSAT of every finite case + verified
  lower-bound construction => S(3;s,t,u)=23u−1 for all u>=t.
- SAT of a symbolic formula at some parameters is NOT a
  counterexample: the symbolic formula is a relaxation, and SAT only
  shows it is too weak at those parameters. (At (35,2) both families
  were SAT; closure is at (40,2).)
- A valid colouring of [1,23u−1] for some u would refute the claim
  at that cell. None is known to us.
- No symmetry breaking is used in any encoder here.
- Prior claims by others (unrefereed): families (4,4),(4,5),(4,6),
  (5,5) claimed proved for all u (jerryj6/book-ramsey-schur); (4,7)
  claimed S(3;4,7,u)=20u−1 for u>=7 (mathdiscoveries/stable-schur,
  2026-12-18). Cells S(3;5,6,6)=137, S(3;5,6,7)=160,
  S(3;5,6,8)=183 were claimed earlier (mjbommar/axeyum, 2026-08-13);
  the family claim here extends those cells to all u>=6.
- This package has not had external or referee review. Priority is
  uncertain; unpublished computation cannot be excluded.
