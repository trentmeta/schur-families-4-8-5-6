# Verification summary

Prepared with AI assistance. Date: 2026-12-22. No prior claim found
as of 2026-12-22; priority uncertain.

## Symbolic instances (u >= 41)

Solver Kissat 4.0.5, sequential, DRAT output, configuration
`--eliminate=false --sweep=false --preprocessweep=false` (the default
configuration stalls in bounded variable elimination on these
instances; tuning affects search only, the instance is unchanged,
and both results are independently proof-checked). No symmetry
breaking.

| Instance | Vars / clauses | Result | Wall | Max RSS | Conflicts |
|---|---|---|---|---|---|
| F(4,8,35,2) | 133,824 / 52,774,259 | SAT (inconclusive) | 121.36 s | 3,953 MB | 7,901 |
| F(5,6,35,2) | 132,192 / 51,776,633 | SAT (inconclusive) | 137.02 s | 3,864 MB | 12,010 |
| F(4,8,40,2) | 152,684 / 69,246,399 | UNSAT | 652.82 s | 5,334 MB | 51,298 |
| F(5,6,40,2) | 150,822 / 67,947,588 | UNSAT | 1,362.63 s | 5,225 MB | 53,640 |

Wall times include machine contention, notably F(5,6,40,2)
(process time 697.39 s). SAT at (35,2) means the relaxation was too
weak there; the models were verified clause-by-clause (0 unsatisfied
of about 52.8M / 51.8M clauses) and are not counterexamples.
Closure is at (40,2).

Proof checking, both (40,2) instances:

- Clause audit (`code/audit_cnf.c`): family counts exact,
  0 duplicate clauses, AUDIT OK.
- (4,8): DRAT 4,962,007 bytes; drat-trim `s VERIFIED` in 114.99 s,
  core 100,606 of 69,246,399 clauses, 0 RAT lemmas; LRAT emitted and
  lrat-check VERIFIED in 37.96 s.
- (5,6): DRAT 5,097,521 bytes; drat-trim `s VERIFIED` in 181.70 s,
  core 96,915 of 67,947,588 clauses, 0 RAT lemmas; LRAT emitted and
  lrat-check VERIFIED in 62.11 s.
- DRAT proofs are in `certificates/symbolic/`. Raw CNFs and LRATs
  are large artefacts outside the repository; exact sizes and
  SHA-256 hashes in `HOSTING.md` and `LARGE_ARTEFACTS.sha256`.

## Finite cases (u <= 40)

68 cases: (4,8) u=8..40, (5,6) u=6..40, each at N=23u−1, seed-3
clause encoding (`checker/finite.py`). Every case: clause-audited
(`checker/audit_cnf.py`, audit PASS), external CaDiCaL UNSAT,
drat-trim VERIFIED. Certificates (CNF.gz + DRAT.gz, 138 files including JSON summaries)
ship as `finite-certificates.tar.gz`, attached to
[Release v1.0](https://github.com/trentmeta/schur-families-4-8-5-6/releases/tag/v1.0)
(it is not in the repository tree). Download it into
`certificates/`, then extract it at the repository root
(`tar -xzf certificates/finite-certificates.tar.gz`) to restore
`certificates/finite/`. Per-case s, t, u, N, result, and timings are
then in `certificates/finite/all_finite.json` (58 cases, u<=35) and
`certificates/finite/finite_ext.json` (10 cases, u=36..40).
Total finite solve time about 513 s.

## Lower bound

Base 2-colourings of [1,22] in `colourings/chi2_4_8.txt`
(`1122222112222112222211`) and `colourings/chi2_5_6.txt`
(`1112222222222222222111`). Band construction (REDUCTION.md
Section 1) machine-checked with the independent bitset-DP verifier
`checker/verify.py`: VALID for (4,8) u in [8,200] and (5,6) u in
[6,200]. The Section 1 proof covers all u>=t.

## Calibration and audit

- Encoder variable/clause counts match published instances exactly:
  F(4,4,20,2) 18,900 / 1,996,991; F(4,5,30,1) 32,414 / 5,218,154;
  F(4,6,30,2) 64,232 / 16,004,257; F(5,5,30,3) 100,746 / 31,176,775;
  F(4,7,30,3) 112,148 / 36,567,039.
- F(4,6,30,2) reproduced UNSAT end to end under CaDiCaL 3.1.1
  (161 s) and Kissat 4.0.5 (98 s), DRAT+LRAT verified. This
  reproduces a previously claimed family as an encoder check; it is
  not part of the (4,8)/(5,6) claim.
- Independent reduction audit (separate adversarial pass, no solver
  run): verdict SOUND, no mathematical gap. Its documentation notes
  are reconciled in REDUCTION.md (seed-3 finite encoding stated
  explicitly; finite proofs are DRAT + drat-trim, symbolic proofs
  additionally have LRAT + lrat-check).
- Hash binding: `SHA256SUMS.txt` covers every repository file
  (except itself) plus the Release v1.0 finite-certificates
  archive at its download path,
  `certificates/finite-certificates.tar.gz`;
  `LARGE_ARTEFACTS.sha256` binds the external CNFs and LRATs, so a
  regenerated CNF matching its hash is byte-identical to the proved
  instance.
