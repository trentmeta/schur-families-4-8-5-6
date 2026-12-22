# Checker + finite cases

Prepared with AI assistance.

The finite certificates ship as `finite-certificates.tar.gz`,
attached to
[Release v1.0](https://github.com/trentmeta/schur-families-4-8-5-6/releases/tag/v1.0)
(not in the repository tree). Download it into `../certificates/`,
then extract it at the repository root
(`tar -xzf certificates/finite-certificates.tar.gz`) to restore
`../certificates/finite/` before using the paths below.

- `verify.py` — independent exact colouring verifier (bitset DP +
  witness reconstruction; brute-force cross-validation in
  `--selftest`). Usage: `python3 verify.py S T U colouring.txt`
- `lower_bound.py` — explicit valid colouring of [1,23u−2] for both
  families (band construction, REDUCTION.md Section 1), verified
  for u up to 200.
- `finite.py` — finite-case encoder: exactly-one-colour + seed-3
  solution clauses + CEGAR witness clauses; no symmetry breaks.
  UNSAT soundness needs only clause validity. Needs PySAT
  (Cadical195) for the incremental loop.
  Usage: `python finite.py S T U N --cnf out.cnf --colouring out.txt`
  with N = 23u−1 for the cases in `../certificates/finite/`.
- `audit_cnf.py` — re-checks every clause of an exported finite CNF
  against the definitions. Usage: `python3 audit_cnf.py S T U file.cnf`
  (N is read from the CNF header; the (s,t,u,N) binding for the
  shipped certificates is recorded in the JSON summaries beside them.)
- `run_all_finite.py` — regenerates the 58 finite cases with u<=35,
  each solve + audit + external CaDiCaL + drat-trim. The u=36..40
  extension certificates are shipped alongside; see
  `../certificates/finite/finite_ext.json`.

External tools for proof checking: CaDiCaL, Kissat, drat-trim,
lrat-check (install separately; see ../README.md).
