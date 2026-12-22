# Large artefacts: sizes, hashes, hosting, regeneration

Prepared with AI assistance. Date: 2026-12-22.

The repository alone is reproducible: the symbolic CNFs regenerate
deterministically from `code/encoder.c` in seconds, and the included
DRAT proofs (about 5 MB each) can be checked against the regenerated
CNFs with drat-trim. The large files below are therefore archival
convenience, not a requirement for checking the result. They are
kept out of the git repository because GitHub blocks files over
100 MiB in a repository. The finite-case certificates are not among
these large artefacts: they ship as `finite-certificates.tar.gz`,
attached to
[Release v1.0](https://github.com/trentmeta/schur-families-4-8-5-6/releases/tag/v1.0)
(it is not in the repository tree; GitHub web upload rejects files
of 25 MB or more). Download it into `certificates/`, then extract
at the repository root with
`tar -xzf certificates/finite-certificates.tar.gz` to restore
`certificates/finite/`.

## The large files

| File | Bytes | SHA-256 |
|---|---|---|
| sym_4_8_B40_J2.cnf | 1,470,447,344 | 46a856c4e0a08f886dad3fe6b7ebd6238e7148eddc70a732de2bc8b968983b01 |
| sym_5_6_B40_J2.cnf | 1,441,471,827 | db4ed4ce38ec60d245cb10cbe764a9c6eeddab76a501cabaa5e85d3f13eff08e |
| sym_4_8_B40_J2.lrat | 622,895,308 | f56d53a1843e413db55542b88c8d61ab1875e8dc4041b994dfdc00244317666d |
| sym_5_6_B40_J2.lrat | 611,552,917 | 95156adaeb1d2c1bd549404c749c24a3792afdc167aeef355473dcb3ac75867c |
| sym_4_8_B40_J2.drat (in repo) | 4,962,007 | 3889ac2d48de74523e755d4807482becfb30a6b94b7358d6b5e63ad35ac77be4 |
| sym_5_6_B40_J2.drat (in repo) | 5,097,521 | 33449b78a8708f40ae060027ef04a5cab10d97e05520f99dabf8db6efa399a61 |

Total external: 4,146,367,396 bytes (about 4.15 GB). The same hashes
are in `LARGE_ARTEFACTS.sha256` for `sha256sum -c` after download or
regeneration (CNFs regenerate; LRATs regenerate by running
drat-trim on CNF + DRAT, though byte-identity of a regenerated LRAT
depends on the drat-trim version, so treat the LRAT hash as binding
the archived copy, not a regeneration target).

## Regeneration (no hosting needed)

```sh
cc -O2 -o encoder code/encoder.c
./encoder sym 4 8 40 2 sym_4_8_B40_J2.cnf
./encoder sym 5 6 40 2 sym_5_6_B40_J2.cnf
sha256sum -c LARGE_ARTEFACTS.sha256   # CNF lines must match
```

Generation takes seconds and about 1.5 GB of disk per CNF. Then
either check the included DRAT proof against the regenerated CNF:

```sh
drat-trim sym_4_8_B40_J2.cnf certificates/symbolic/sym_4_8_B40_J2.drat
```

(expect `s VERIFIED`), or re-solve from scratch, about 11–23 minutes
and about 6 GB RAM with Kissat 4.0.5:

```sh
kissat --eliminate=false --sweep=false --preprocessweep=false \
  sym_4_8_B40_J2.cnf sym_4_8_B40_J2.drat
```

## Hosting options for the archival copies

**Recommended: Zenodo record with a DOI.** Zenodo accepts up to
100 files and 50 GB total per record, assigns a DOI, and is the
standard archival home for research artefacts of this size; the
adjacent (4,7) family claim and the earlier (4,4)–(5,5) certificate
archives are also on Zenodo, so the audience already looks there.
Upload the four large files (optionally gzipped, which shrinks CNFs
substantially) plus a copy of this repository, then link the DOI
from the README. Note: Zenodo metadata requires a creator name, and
publishing is effectively permanent, so the exact record text needs
the same approval as any other public text.

**Alternative: GitHub release assets.** Each release asset must be
under 2 GiB; all four files qualify individually (largest is
1.47 GB), with up to 1,000 assets per release and no total-size or
bandwidth limit. This keeps everything under one repository and
needs no new account, but release assets are less archival than a
DOI record and can be deleted or replaced by the repository owner,
so they are weaker evidence of the exact bytes at announcement time.
The hashes in this repository mitigate that: any copy, wherever
hosted, must match `LARGE_ARTEFACTS.sha256`.

**Not recommended: Git LFS.** Per-file limits would allow these
files, but LFS storage/bandwidth quotas on free plans make a 4 GB
public artefact a recurring cost and a clone-time burden, for no
archival benefit over the two options above.

Either way, announce only after the hosted copies are uploaded and
their hashes re-verified against `LARGE_ARTEFACTS.sha256`.
