# Ahmed–Schaal Schur families (4,8) and (5,6): S(3;4,8,u) = 23u−1 and S(3;5,6,u) = 23u−1

Prepared with AI assistance.

**Candidate exact values, computational proof package, 2026-12-22:**

- **S(3;4,8,u) = 23u−1 for all integers u ≥ 8**
- **S(3;5,6,u) = 23u−1 for all integers u ≥ 6**

These are the (s,t) = (4,8) and (5,6) families of the Ahmed–Schaal
generalized Schur conjecture. No prior claim found as of 2026-12-22.
Priority is uncertain: unpublished or private computation cannot be
excluded, and this package has not had external or referee review.
No novelty, priority, or "first" claim is made.

## What the numbers mean, in plain terms

Colour the numbers 1, 2, 3, … with three colours. Colour 1 must avoid
a solution to x1+x2+x3 = x4 with all four numbers colour 1. Colour 2
must avoid x1+…+x7 = x8 all in colour 2 (for the first family), and
colour 3 must avoid x1+…+x_{u−1} = x_u all in colour 3. Repetition
is allowed; the numbers need not be distinct.

S(3;4,8,u) is the smallest N where this becomes impossible: every
3-colouring of [1,N] is forced to contain one of those monochromatic
solutions. The result above says that forcing point is exactly
N = 23u−1, for every u ≥ 8. One number less, N = 23u−2, can still be
coloured safely, and the explicit safe colouring is in this package.
The second family is the same statement with colour 1 avoiding
x1+…+x4 = x5 and colour 2 avoiding x1+…+x5 = x6, for every u ≥ 6.

Formally, L(k) is x1+…+x_{k−1} = x_k in positive integers, and
S(3;s,t,u) is the least N forcing a colour-1 L(s), colour-2 L(t), or
colour-3 L(u) solution, colours labelled. Ahmed–Schaal Conjecture 2
predicts S(3;s,t,u) = (st−t−1)u−1 for 4 ≤ s ≤ t ≤ u. Both families
here have st−t−1 = 23. See `DEFINITIONS.md`.

Neighbouring families claimed earlier by others (unrefereed):
(4,4), (4,5), (4,6), (5,5), and (4,7) with S(3;4,7,u) = 20u−1.
This package claims only (4,8) and (5,6), not the general conjecture
and not cells with u < t, which are a different labelled problem.

## How the proof works

Each family is split at u = 41. See `REDUCTION.md` for the full
encoding and soundness proof.

1. **All large u at once (u ≥ 41).** A single symbolic SAT formula
   F(s,t,40,2) encodes colourings for every u ≥ 41 simultaneously,
   using expressions au+b in place of numbers. It is UNSAT for both
   families, which proves no safe colouring of [1,23u−1] exists for
   any u ≥ 41. The encoding design follows the published symbolic
   design in jerryj6/book-ramsey-schur (`sat/schur/SYMBOLIC_DESIGN.md`
   and paper Section 3); the implementation in `code/` is original.
   No symmetry breaking is used anywhere.
2. **Finite cases (u ≤ 40).** One direct CNF per case at N = 23u−1:
   (4,8) u = 8..40 and (5,6) u = 6..40, 68 cases, all UNSAT. The
   finite encoding is the seed-3 clause encoding in
   `checker/finite.py` (exactly-one-colour clauses plus valid
   solution clauses; UNSAT soundness needs only clause validity, and
   every clause is re-checked by `checker/audit_cnf.py`).
3. **Lower bound (all u).** An explicit band colouring of [1,23u−2]
   built from a verified 2-colouring of [1,22] (`colourings/`),
   proved in `REDUCTION.md` Section 1 and machine-checked for
   u up to 200 in both families. So 23u−1 is not just an upper bound;
   it is exact.

## Verification summary

Full detail in `VERIFICATION.md`. Headlines:

| Instance | Variables / clauses | Result | Solver |
|---|---|---|---|
| F(4,8,40,2) | 152,684 / 69,246,399 | UNSAT, 653 s | Kissat 4.0.5 |
| F(5,6,40,2) | 150,822 / 67,947,588 | UNSAT, 1,363 s wall | Kissat 4.0.5 |
| 68 finite cases | per case in the JSON summaries inside `finite-certificates.tar.gz` (attached to [Release v1.0](https://github.com/trentmeta/schur-families-4-8-5-6/releases/tag/v1.0)) | all UNSAT | CaDiCaL |

- Symbolic CNFs independently clause-audited (`code/audit_cnf.c`:
  family counts exact, 0 duplicate clauses).
- Symbolic proofs: DRAT checked by drat-trim (`s VERIFIED`, 0 RAT
  lemmas) and LRAT checked by lrat-check (VERIFIED), both families.
  The DRAT proofs are in `certificates/symbolic/` (about 5 MB each).
  The raw CNFs (about 1.4 GB each) and LRATs (about 0.6 GB each) are
  not in this repository; see `HOSTING.md` for their exact sizes,
  SHA-256 hashes, hosting options, and regeneration instructions.
  Regenerating a CNF from `code/encoder.c` and matching its hash
  binds it byte-for-byte to the proved instance.
- Finite certificates (CNF.gz + DRAT.gz for all 68 cases, 138 files
  including the JSON summaries) ship as a single archive,
  `finite-certificates.tar.gz`, attached to [Release v1.0](https://github.com/trentmeta/schur-families-4-8-5-6/releases/tag/v1.0) (it is not in the repository tree). Download it into `certificates/`, then extract it at the
  repository root to restore the `certificates/finite/` directory:

  ```sh
  tar -xzf certificates/finite-certificates.tar.gz
  ```

  Each case was solved by external CaDiCaL and its DRAT proof
  verified by drat-trim.
- Lower-bound colourings verified by the independent checker
  `checker/verify.py`.
- The reduction argument was independently audited in a separate
  adversarial pass: verdict SOUND, no mathematical gap.
- Encoder calibration: clause/variable counts match published
  instances exactly, including F(4,6,30,2) at 64,232 variables /
  16,004,257 clauses, reproduced UNSAT with verified proofs.

## Reproduce it

Requirements: a C compiler, Python 3, and for full proof checking a
SAT solver with DRAT output (Kissat 4.0.5 or CaDiCaL), drat-trim,
and lrat-check. Regenerating and solving a symbolic instance needs
roughly 6 GB of RAM and about 1.5 GB of disk per instance.

Quick checks (seconds to minutes):

```sh
./run_all.sh quick
```

This builds the encoder/auditor, verifies the lower-bound colourings,
checks encoder counts against the published calibration instances,
and audits one finite certificate.

Full symbolic reproduction, one family at a time:

```sh
./run_all.sh symbolic 4 8    # or: ./run_all.sh symbolic 5 6
```

This regenerates F(s,t,40,2), audits every clause family, checks the
SHA-256 against `LARGE_ARTEFACTS.sha256`, solves with Kissat if
`KISSAT` is set in the environment, and verifies the resulting DRAT
proof with drat-trim if `DRAT_TRIM` is set. Without those tools it
stops after regeneration, audit, and hash check, which already binds
the instance to the certificate in this repository: the included
DRAT proof can then be checked against the regenerated CNF with any
DRAT checker.

Finite cases: certificates are in
`finite-certificates.tar.gz`, attached to [Release v1.0](https://github.com/trentmeta/schur-families-4-8-5-6/releases/tag/v1.0); download it into `certificates/`, then extract it at the
repository root first (`tar -xzf
certificates/finite-certificates.tar.gz`, which `./run_all.sh quick`
also does automatically if the archive is present). Checking is then `gunzip` +
drat-trim per case, or regenerate with `checker/finite.py S T U N`
where N = 23u−1. Recorded invocations, sizes, and timings are in
`certificates/finite/all_finite.json` and
`certificates/finite/finite_ext.json` after extraction.

## Files

- `DEFINITIONS.md` — frozen definitions and claim scope.
- `REDUCTION.md` — encoding and soundness proof.
- `VERIFICATION.md` — timings, proof-check results, hash binding.
- `HOSTING.md` — large CNF/LRAT sizes, hashes, hosting options.
- `code/` — symbolic encoder, clause auditor, colouring tools.
- `checker/` — independent colouring verifier, finite-case encoder
  and auditor, lower-bound constructor.
- `certificates/symbolic/` — DRAT proofs for both symbolic instances.
- `finite-certificates.tar.gz` (attached to [Release v1.0](https://github.com/trentmeta/schur-families-4-8-5-6/releases/tag/v1.0), not in the repository tree) — archive of the
  CNF.gz + DRAT.gz certificates for all 68 finite cases (138 files);
  extract at the repository root to restore `certificates/finite/`.
- `colourings/` — base 2-colourings of [1,22] and sample lower-bound
  colourings.
- `SHA256SUMS.txt` — hashes of every file in this repository.
- `LARGE_ARTEFACTS.sha256` — hashes of the large CNF/LRAT artefacts
  held outside the repository.
- `run_all.sh` — reproduction driver.

## Licence

MIT, see `LICENSE`.
