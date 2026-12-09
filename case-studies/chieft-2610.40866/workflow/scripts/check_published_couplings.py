"""Benchmarks of the derived couplings against published fits.

    ref34   h_D G1 and h_D G2 against fit set 1 of Fernandez-Ramirez et al. (paper ref. [34])
    ref37   the Breit-Wigner C5A(0) against the fit of Alvarez-Ruso et al. (paper ref. [37])

The published numbers are parameters (ref34_hD_G1, ...), quoted from the paper's text;
the paper does not give their location in the cited sources.
"""
import json
import sys

from common import params, rel_diff, write_check

p = params()
c = json.load(open("results/steps/derived_couplings/couplings.json"))
which = sys.argv[1]
if which == "ref34":
    v, tol = c["pole"], p["tol_ref34_rel"]
    r1 = rel_diff(v["hD_G1"], p["ref34_hD_G1"])
    r2 = rel_diff(v["hD_G2"], p["ref34_hD_G2"])
    write_check(r1 <= tol and r2 <= tol,
                {"hD_G1": v["hD_G1"], "hD_G2": v["hD_G2"], "rel_G1": r1, "rel_G2": r2},
                f"both relative differences <= {tol}")
elif which == "ref37":
    c5 = c["breit_wigner"]["C5A0"]
    lo = p["ref37_C5A0"] - p["ref37_C5A0_unc"]
    hi = p["ref37_C5A0"] + p["ref37_C5A0_unc"]
    write_check(lo <= c5 <= hi, {"C5A0_breit_wigner": c5, "interval": [lo, hi]},
                "C5A(0) inside the published central value +- its quoted uncertainty")
else:
    raise SystemExit(f"unknown benchmark {which}")
