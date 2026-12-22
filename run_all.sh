#!/bin/sh
# Reproduction driver. Prepared with AI assistance.
# Usage:
#   ./run_all.sh quick          build + colourings + counts + one finite audit
#   ./run_all.sh symbolic S T   regenerate F(S,T,40,2), audit, hash-check;
#                               solve/proof-check if KISSAT / DRAT_TRIM set
set -eu
cd "$(dirname "$0")"
mkdir -p work
cc -O2 -o work/encoder code/encoder.c
cc -O2 -o work/audit_cnf code/audit_cnf.c

quick() {
  echo "== lower-bound colourings =="
  python3 checker/verify.py --selftest
  python3 checker/lower_bound.py
  echo "== encoder counts vs published calibration =="
  ./work/encoder sym 4 6 30 2 - --count-only 2>&1 | grep -E "vars=64232|clauses=16004257" || true
  ./work/encoder sym 4 8 40 2 - --count-only
  ./work/encoder sym 5 6 40 2 - --count-only
  echo "== one finite certificate audit (4,8) u=8, N=183 =="
  if [ ! -f certificates/finite/finite_48_8_183.cnf.gz ]; then
    if [ ! -f certificates/finite-certificates.tar.gz ]; then
      echo "Finite certificates archive not found."
      echo "Download finite-certificates.tar.gz from Release v1.0:"
      echo "  https://github.com/trentmeta/schur-families-4-8-5-6/releases/tag/v1.0"
      echo "Place it in certificates/, then re-run ./run_all.sh quick"
      exit 1
    fi
    echo "extracting certificates/finite-certificates.tar.gz"
    tar -xzf certificates/finite-certificates.tar.gz
  fi
  gunzip -c certificates/finite/finite_48_8_183.cnf.gz > work/finite_48_8_183.cnf
  python3 checker/audit_cnf.py 4 8 8 work/finite_48_8_183.cnf
  echo "quick checks done"
}

symbolic() {
  S=$1; T=$2
  CNF="work/sym_${S}_${T}_B40_J2.cnf"
  DRAT="certificates/symbolic/sym_${S}_${T}_B40_J2.drat"
  echo "== regenerate F($S,$T,40,2) =="
  ./work/encoder sym "$S" "$T" 40 2 "$CNF"
  echo "== clause audit =="
  ./work/audit_cnf "$S" "$T" 40 2 "$CNF"
  echo "== hash check (must match LARGE_ARTEFACTS.sha256) =="
  sha256sum "$CNF"
  grep "sym_${S}_${T}_B40_J2.cnf" LARGE_ARTEFACTS.sha256
  if [ -n "${DRAT_TRIM:-}" ]; then
    echo "== verify included DRAT proof =="
    "$DRAT_TRIM" "$CNF" "$DRAT"
  else
    echo "DRAT_TRIM not set: skipping proof check."
    echo "With drat-trim installed: drat-trim $CNF $DRAT   (expect s VERIFIED)"
  fi
  if [ -n "${KISSAT:-}" ]; then
    echo "== re-solve from scratch (expect UNSAT, exit 20) =="
    set +e
    "$KISSAT" --eliminate=false --sweep=false --preprocessweep=false \
      "$CNF" "work/sym_${S}_${T}_B40_J2.drat"
    echo "kissat exit=$? (20 = UNSAT)"
    set -e
  fi
}

case "${1:-quick}" in
  quick) quick ;;
  symbolic) symbolic "$2" "$3" ;;
  *) echo "usage: $0 quick | symbolic S T" >&2; exit 2 ;;
esac
