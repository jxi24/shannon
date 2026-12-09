"""Check: the paper's displayed width formulas, Eq. (43) for Delta -> N pi and Eq. (47) for
Delta+ -> gamma p, evaluated with the couplings the UFO derives, return the input widths.

This ties the formulas printed in the paper to the expressions the code uses (the UFO
derives h_D, G1 and G2 by inverting its own versions of them): if the paper's formula
and the code's differ, for example by the factor of four the paper notes between its
Eq. (43) and Eq. (B.7) of its Ref. [34], this check fails.
"""
import json
import math

from common import params, rel_diff, write_check

p = params()
tol = p["tol_width_formula_rel"]
c = json.load(open("results/steps/derived_couplings/couplings.json"))
observed, ok = {}, True
for variant in ("pole", "breit_wigner"):
    v = c[variant]
    mD, mN, k, fpi = v["MDelta"], v["MNucleon"], v["kPiDelta"], v["fPi"]
    EN = math.sqrt(k ** 2 + mN ** 2)
    g_npi = v["hD"] ** 2 * k ** 3 * (EN + mN) / (12 * math.pi * fpi ** 2 * mD)      # Eq. (43)
    xi = (mD - mN) / (mD + mN)
    g_ngam = (v["ee"] ** 2 * (mD - mN) ** 4 * (mD + mN) ** 2 / (64 * math.pi * mD ** 3 * mN ** 2)
              * (v["G1"] ** 2 / xi + v["G1"] * v["G2"] + xi * v["G2"] ** 2))      # Eq. (47)
    r1, r2 = rel_diff(g_npi, v["GamNPi"]), rel_diff(g_ngam, v["GamNGam"])
    observed[variant] = {"Eq43_GeV": g_npi, "input_GamNPi_GeV": v["GamNPi"], "rel_43": r1,
                         "Eq47_GeV": g_ngam, "input_GamNGam_GeV": v["GamNGam"], "rel_47": r2}
    ok = ok and r1 <= tol and r2 <= tol
write_check(ok, observed, f"relative difference <= {tol} for both formulas, both variants")
