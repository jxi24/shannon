"""Compare MadGraph + Pythia, with two Pythia tunes, to the ATLAS 13 TeV normalised Z pT
and phi* distributions shipped with Rivet: chi-square per tune over the whole range and
over the region the parton shower alone describes (pT below a cut), and two plots.

    compare.py <pt_shower_max> <tune>=<yoda> [<tune>=<yoda> ...]
"""
import glob
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yoda  # noqa: E402

ANA = "ATLAS_2019_I1768911"
HISTS = {"d27-x01-y01": ("Z pT [GeV]", "zpt.png"), "d28-x01-y01": ("phi*_eta", "phistar.png")}
out = os.environ["SHANNON_OUT"]
pt_shower_max = float(sys.argv[1])
tunes = dict(arg.split("=", 1) for arg in sys.argv[2:])
ref = yoda.read(glob.glob(f"/opt/env/share/Rivet/{ANA}.yoda*")[0])
mc = {tune: yoda.read(path) for tune, path in tunes.items()}


def find(objects, hist):
    """The analysis's histogram, whatever option suffix (:LMODE=EL) Rivet put in its path."""
    for path, obj in objects.items():
        if path.startswith(f"/{ANA}") and path.endswith(f"/{hist}") and "/RAW/" not in path:
            return obj
    raise KeyError(f"{hist} not in the Rivet output")


def data_of(hist):
    r = ref[f"/REF/{ANA}/{hist}"]
    err = np.sqrt([sum(max(abs(lo), abs(hi)) ** 2 for lo, hi in (b.err(s) for s in r.sources()))
                   for b in r.bins()])
    return np.array(r.xEdges(), dtype=float), np.array(r.vals(), dtype=float), err


table = {}
for hist, (label, png) in HISTS.items():
    edges, data, err = data_of(hist)
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(5.5, 5), sharex=True,
                                      gridspec_kw={"height_ratios": [3, 1.3]})
    x = 0.5 * (edges[:-1] + edges[1:])
    top.errorbar(x, data, yerr=err, fmt="o", ms=3, color="k", label="ATLAS 13 TeV", zorder=3)
    bottom.errorbar(x, np.ones_like(x), yerr=err / data, fmt="o", ms=3, color="k", zorder=3)
    for tune in tunes:
        h = find(mc[tune], hist)
        pred = np.array(h.vals(), dtype=float)
        var = np.diag(np.asarray(h.covarianceMatrix(), dtype=float))
        pulls2 = (pred - data) ** 2 / (err ** 2 + var)
        row = {"chi2": float(pulls2.sum()), "ndof": int(pred.size),
               "chi2_ndof": float(pulls2.sum() / pred.size),
               "mc_over_data_uncertainty": float(np.median(np.sqrt(var) / err))}
        if hist == "d27-x01-y01":
            low = edges[1:] <= pt_shower_max
            row["shower_region"] = {"pt_max": pt_shower_max, "chi2": float(pulls2[low].sum()),
                                    "ndof": int(low.sum()),
                                    "chi2_ndof": float(pulls2[low].sum() / low.sum())}
        table.setdefault(hist, {})[tune] = row
        line = top.step(edges, np.append(pred, pred[-1]), where="post", label=f"MG5 + Pythia ({tune})")
        bottom.step(edges, np.append(pred / data, pred[-1] / data[-1]), where="post",
                    color=line[0].get_color())
    top.set_xscale("log")
    top.set_yscale("log")
    top.set_ylabel("1/σ dσ/dx")
    top.legend(frameon=False)
    if hist == "d27-x01-y01":
        for ax in (top, bottom):
            ax.axvline(pt_shower_max, color="0.6", ls=":", lw=1)
    bottom.axhline(1, color="0.5", lw=0.8)
    bottom.set_ylim(0.6, 1.4)
    bottom.set_ylabel("MC / data")
    bottom.set_xlabel(label)
    fig.tight_layout()
    fig.savefig(os.path.join(out, png), dpi=150, metadata={"Software": None})
    plt.close(fig)

with open(os.path.join(out, "chi2.json"), "w") as fh:
    json.dump(table, fh, indent=1, sort_keys=True)
