"""Check: the semi-analytic evaluation of the UFO (tables.py, curve `base`) reproduces the
Sherpa photoproduction scan to within one percent, as Appendix E states ("reproduces
the Sherpa scan to within one percent when run with Sherpa's prescriptions"). Every
variant curve of Figs. 2, A3, A4 and the running-width factors rest on this.

The paper does not say over which energies; this check uses every Sherpa point inside
the table's energy range whose cross section is at least check_sigma_floor_frac of the
channel's maximum, with the table interpolated linearly to the Sherpa energy (the two
grids differ). The repository contains no script that made this comparison.
"""
import csv
from collections import defaultdict

import numpy as np

from common import params, rel_diff, write_check

p = params()
tol, floor = p["tol_semianalytic_vs_sherpa_rel"], p["check_sigma_floor_frac"]
sh = defaultdict(list)
for r in csv.DictReader(open("results/steps/sherpa_photo/sherpa_photo.csv")):
    sh[r["channel"]].append((float(r["E"]), float(r["sigma_ub"])))
tab = defaultdict(list)
for r in csv.DictReader(open("results/steps/tables_photo/photo_curves.csv")):
    if r["curve"] == "base":
        tab[r["channel"]].append((float(r["Egamma"]), float(r["sigma_ub"])))
observed, ok = {}, True
for ch in sorted(sh):
    E, S = np.array(sorted(tab[ch])).T
    smax = max(s for _, s in sh[ch])
    devs = [(e, rel_diff(s, float(np.interp(e, E, S)))) for e, s in sorted(sh[ch])
            if E[0] <= e <= E[-1] and s >= floor * smax]
    worst = max(devs, key=lambda t: t[1]) if devs else None
    observed[ch] = {"compared": len(devs), "worst": worst}
    ok = ok and worst is not None and worst[1] <= tol
write_check(ok, observed, f"|table/Sherpa - 1| <= {tol} at every judged point")
