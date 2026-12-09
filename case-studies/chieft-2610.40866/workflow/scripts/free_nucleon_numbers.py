"""The numbers Sec. V and Appendix E quote about the free-nucleon comparisons, computed
from the scans and the data with written-down definitions.

The paper gives these numbers in words ("the peak is about 30% too high and sits about
15 MeV above the data", "a factor of three at E_gamma = 0.5 GeV", "about 80% above the
data") without saying how they were measured, and the repository has no code that
computes them. The definitions below are this workflow's, declared before any result
exists; a claim built on them tests the paper's wording under these definitions only.

Data: photoproduction points are combined into bins of numbers_photo_data_bin_GeV
(error-weighted mean); ANL/BNL are the Wilkinson re-analysis with W < 1.4 GeV, the
selection free_nucleon/figures.py plots.
"""
import csv
import json
import os
from collections import defaultdict

import numpy as np

from common import params, write_json

p = params()
DATA = "chieft/paper/free_nucleon/data"
FILES = {"ppim": "said_gn_ppiminus_SGT.csv", "npip": "said_gp_npiplus_SGT.csv",
         "ppi0": "said_gp_ppi0_SGT.csv", "npi0": "gn_npi0_integrated.csv"}


def read(path):
    with open(path) as fh:
        return list(csv.DictReader(r for r in fh if not r.startswith("#")))


def binned_data(ch):
    w = p["numbers_photo_data_bin_GeV"]
    acc = defaultdict(lambda: [0.0, 0.0])
    for r in read(os.path.join(DATA, FILES[ch])):
        E, s, e = float(r["E_gamma_MeV"]) / 1e3, float(r["sigma_exp_ub"]), float(r["err_ub"])
        if e > 0:
            b = round(E / w)
            acc[b][0] += s / e ** 2
            acc[b][1] += 1 / e ** 2
    return np.array(sorted((b * w, a / n) for b, (a, n) in acc.items())).T


def curve(rows, ch, x, **match):
    pts = sorted((float(r[x]), float(r["sigma_ub"])) for r in rows if r["channel"] == ch
                 and all(r[k] == v for k, v in match.items()))
    return np.array(pts).T


sherpa = read("results/steps/sherpa_photo/sherpa_photo.csv")
var = read("results/steps/tables_photo/photo_curves.csv")
lo, hi = p["numbers_photo_range_GeV"]
tail = p["numbers_tail_egamma_GeV"]
photo = {}
for ch in FILES:
    Ed, Sd = binned_data(ch)
    keep = (Ed >= lo) & (Ed <= hi)
    Ed, Sd = Ed[keep], Sd[keep]
    i_d = int(np.argmax(Sd))
    curves = {"this_work": curve(sherpa, ch, "E")}
    for name in ("vec", "bw"):
        curves[name] = curve(var, ch, "Egamma", curve=name)
    res = {"data_peak_GeV": float(Ed[i_d]), "data_peak_ub": float(Sd[i_d])}
    for name, (E, S) in curves.items():
        m = (E >= lo) & (E <= hi)
        i_m = int(np.argmax(np.where(m, S, -np.inf)))
        model_at = np.interp(Ed, E, S)
        rising = Ed <= Ed[i_d]
        j = int(np.argmin(abs(Ed - tail)))
        res[name] = {"peak_GeV": float(E[i_m]), "peak_ub": float(S[i_m]),
                     "peak_ratio_to_data": float(S[i_m] / Sd[i_d]),
                     "peak_shift_GeV": float(E[i_m] - Ed[i_d]),
                     "ratio_at_tail": float(model_at[j] / Sd[j]), "tail_bin_GeV": float(Ed[j]),
                     "max_abs_dev_threshold_to_peak":
                         float(np.max(np.abs(model_at[rising] / Sd[rising] - 1)))}
    photo[ch] = res

# Appendix E: the Delta-only line shapes of gamma p -> p pi0 (Fig. A3).
lines = {n: curve(var, "ppi0", "Egamma", curve=n) for n in ("delta_const", "delta_k3",
                                                            "bw_formula")}
e_pole, e_tail = p["numbers_unitarity_egamma_GeV"], p["numbers_lineshape_tail_egamma_GeV"]
lineshape = {f"{n}_at_{e_pole}_ub": float(np.interp(e_pole, *lines[n])) for n in lines}
lineshape["delta_k3_over_bw_formula_at_tail"] = float(
    np.interp(e_tail, *lines["delta_k3"]) / np.interp(e_tail, *lines["bw_formula"]))
for n, (E, S) in lines.items():
    lineshape[f"{n}_peak_GeV"] = float(E[int(np.argmax(S))])

# Sec. V B and Appendix E: CC single pion against ANL/BNL, W < 1.4 GeV.
cc_rows = read("results/steps/sherpa_cc/sherpa_cc.csv")
w_rows = read("results/steps/tables_cc/running_width_cc.csv")
wcut = "%g" % p["W_cut_free_GeV"]
data = defaultdict(list)
for r in read(os.path.join(DATA, "anl_bnl_cc1pip.csv")):
    if r["wcut"] == wcut and r["correction"] == "wilkinson":
        data[r["channel"]].append((float(r["E_mid"]), float(r["sigma_ub"])))
cc = {}
for ch, pts in data.items():
    E, S = curve(cc_rows, ch, "E")
    Ew = np.array(sorted((float(r["E_nu"]), float(r["w"])) for r in w_rows
                         if r["channel"] == ch and r["wmax"] == wcut)).T
    em, sd = np.array(pts).T
    model = np.interp(em, E, S)
    cc[ch] = {"sum_model_over_sum_data": float(model.sum() / sd.sum()),
              "sum_running_width_over_sum_data":
                  float((model * np.interp(em, *Ew)).sum() / sd.sum()),
              "data_points": int(len(em))}

write_json("numbers.json", {
    "photoproduction": photo, "lineshape_ppi0": lineshape, "cc_anl_bnl": cc,
    "definitions": __doc__,
    "not_computable_from_repository_outputs": [
        "App. E: full calculation with running width at the POLE parameters (peak at "
        "0.30 GeV, ~20% too high): no table in tables.py has this curve",
        "App. E: Breit-Wigner parameters with a CONSTANT width (shift by 35 MeV): no table",
        "App. E: the X_pi(W) width of Ref. [34] ('changes the peak by only a few percent'): "
        "no code in the repository",
        "Footnote 4: the Coulomb term of Eq. (46) ('less than a 0.5% impact on electron "
        "scattering'): no code in the repository"]})
