#!/usr/bin/env python3
"""All finite cases for B=35 threshold (u0=36): (4,8) u=8..35, (5,6) u=6..35,
each at N=23u-1. Per case: seed-3 (+CEGAR if needed) solve, clause audit,
external CaDiCaL UNSAT + drat-trim VERIFIED. CNFs/proofs gzipped in
../certificates/finite/ (run from checker/). Prepared with AI assistance.

Note: this measures/completes the finite part only. It does not prove
either family; u>=36 needs the symbolic argument. If the symbolic
threshold B changes, the finite range changes accordingly (per-case cost
here shows extending the range is cheap).
"""
import gzip
import json
import os
import shutil
import subprocess
import time

from audit_cnf import audit
from finite import solve_finite, write_cnf

CADICAL = os.environ.get("CADICAL", "cadical")
DRAT_TRIM = os.environ.get("DRAT_TRIM", "drat-trim")
OUTDIR = os.environ.get("FINITE_OUTDIR", "../certificates/finite")


def gz(path):
    with open(path, "rb") as f_in, gzip.open(path + ".gz", "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    os.remove(path)
    return os.path.getsize(path + ".gz")


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    cases = [(4, 8, u) for u in range(8, 36)] + \
            [(5, 6, u) for u in range(6, 36)]
    rows = []
    t_all = time.time()
    for (s, t, u) in cases:
        N = 23 * u - 1
        t0 = time.time()
        res = solve_finite(s, t, u, N, seed4=False, timeout=900.0,
                           log=lambda *a: None)
        clauses = res.pop("_clauses")
        res.pop("colouring")
        assert res["result"] == "UNSAT", (s, t, u, res)
        cnf = f"{OUTDIR}/finite_{s}{t}_{u}_{N}.cnf"
        write_cnf(cnf, clauses, N, [
            "Prepared with AI assistance.",
            f"Finite case S(3;{s},{t},{u}) at N={N}: exactly-one-colour",
            "+ valid solution clauses (seed |D|<=3 + CEGAR witnesses).",
            "var(n,c) = (n-1)*3 + c. No symmetry-breaking clauses.",
        ])
        t_audit0 = time.time()
        audit(s, t, u, cnf)
        audit_s = time.time() - t_audit0
        t_cad0 = time.time()
        p = subprocess.run([CADICAL, "-q", cnf, cnf + ".drat"],
                           capture_output=True, text=True)
        cad_s = time.time() - t_cad0
        assert p.returncode == 20 and "UNSATISFIABLE" in p.stdout, \
            (s, t, u, p.returncode, p.stdout, p.stderr)
        t_dt0 = time.time()
        p = subprocess.run([DRAT_TRIM, cnf, cnf + ".drat"],
                           capture_output=True, text=True)
        dt_s = time.time() - t_dt0
        assert p.returncode == 0 and "VERIFIED" in p.stdout, \
            (s, t, u, p.returncode, p.stdout[-500:], p.stderr)
        row = {
            "s": s, "t": t, "u": u, "N": N, "result": "UNSAT",
            "seed_clauses": res["seed_clauses"],
            "cegar_iterations": res["cegar_iterations"],
            "cegar_clauses_added": res["cegar_clauses_added"],
            "solve_total_seconds": res["total_seconds"],
            "audit_seconds": round(audit_s, 3),
            "cadical_seconds": round(cad_s, 3),
            "drat_trim_seconds": round(dt_s, 3),
            "cnf_bytes": os.path.getsize(cnf),
            "drat_bytes": os.path.getsize(cnf + ".drat"),
            "wall_seconds": round(time.time() - t0, 3),
        }
        row["cnf_gz_bytes"] = gz(cnf)
        row["drat_gz_bytes"] = gz(cnf + ".drat")
        rows.append(row)
        print(f"({s},{t},{u}) N={N} UNSAT clauses={row['seed_clauses']} "
              f"cegar={row['cegar_iterations']} wall={row['wall_seconds']}s",
              flush=True)
        with open("results/all_finite.json", "w") as f:
            json.dump({"cases": rows,
                       "total_wall_seconds": round(time.time() - t_all, 2)},
                      f, indent=2)
    tot = time.time() - t_all
    print(f"ALL {len(rows)} finite cases UNSAT + audited + DRAT-verified "
          f"in {tot:.1f}s")
    print(f"sum solve={sum(r['solve_total_seconds'] for r in rows):.1f}s "
          f"audit={sum(r['audit_seconds'] for r in rows):.1f}s "
          f"cadical={sum(r['cadical_seconds'] for r in rows):.1f}s "
          f"drat-trim={sum(r['drat_trim_seconds'] for r in rows):.1f}s")
    print(f"cnf.gz total={sum(r['cnf_gz_bytes'] for r in rows)} bytes, "
          f"drat.gz total={sum(r['drat_gz_bytes'] for r in rows)} bytes")
