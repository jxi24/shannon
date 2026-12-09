"""Check (W2 convergence): the Monte Carlo integration error of every Sherpa scan point
that matters is small, and the two CC seeds agree.

Points below a fraction of the channel's maximum (near threshold) are reported but not
judged: their relative error is large by construction and they do not affect any
quoted number. Both the fraction and the tolerance were chosen by the agent writing
this workflow; the paper states neither.
"""
import csv
from collections import defaultdict

from common import params, write_check

p = params()
tol, floor = p["tol_sherpa_rel_err"], p["check_sigma_floor_frac"]
observed, ok = {}, True
for kind in ("photo", "cc"):
    rows = list(csv.DictReader(open(f"results/steps/sherpa_{kind}/sherpa_{kind}.csv")))
    by = defaultdict(list)
    for r in rows:
        by[r["channel"]].append((float(r["E"]), float(r["sigma_ub"]), float(r["err_ub"])))
    for ch, pts in by.items():
        smax = max(s for _, s, _ in pts)
        judged = [(E, e / s) for E, s, e in pts if s >= floor * smax and s > 0]
        worst = max(judged, key=lambda t: t[1]) if judged else None
        observed[f"{kind}:{ch}"] = {"points": len(pts), "judged": len(judged),
                                    "worst_rel_err": worst}
        ok = ok and worst is not None and worst[1] <= tol
write_check(ok, observed, f"err/sigma <= {tol} wherever sigma >= {floor} x channel maximum; "
                          "for CC, err is the two-seed standard error (sherpa_scan.py)")
