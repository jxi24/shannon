"""Chi-square of the Pythia prediction against the ALEPH reference data shipped with
Rivet, for the histograms named on the command line, and a plot of the first one."""
import glob
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yoda  # noqa: E402

ANA = "ALEPH_1996_I428072"
out = os.environ["SHANNON_OUT"]
mc = yoda.read("results/steps/analyse/aleph.yoda")
ref = yoda.read(glob.glob(f"/opt/env/share/Rivet/{ANA}.yoda*")[0])

table = {}
for hist in sys.argv[1:]:
    h, r = mc[f"/{ANA}/{hist}"], ref[f"/REF/{ANA}/{hist}"]
    pred = np.array(h.vals(), dtype=float)
    pred_var = np.diag(np.asarray(h.covarianceMatrix(), dtype=float))
    data = np.array(r.vals(), dtype=float)
    data_var = np.array([sum(max(abs(lo), abs(hi)) ** 2 for lo, hi in (b.err(s) for s in r.sources()))
                         for b in r.bins()])
    chi2 = float(np.sum((pred - data) ** 2 / (data_var + pred_var)))
    table[hist] = {"chi2": chi2, "ndof": int(pred.size), "chi2_ndof": chi2 / pred.size,
                   "mc_over_data_uncertainty": float(np.median(np.sqrt(pred_var / data_var)))}
with open(os.path.join(out, "chi2.json"), "w") as fh:
    json.dump(table, fh, indent=1, sort_keys=True)

first = sys.argv[1]
h, r = mc[f"/{ANA}/{first}"], ref[f"/REF/{ANA}/{first}"]
edges = np.array(r.xEdges(), dtype=float)
x = 0.5 * (edges[:-1] + edges[1:])
fig, ax = plt.subplots(figsize=(5, 3.6))
ax.errorbar(x, r.vals(), yerr=np.sqrt([sum(max(abs(lo), abs(hi)) ** 2 for lo, hi in
                                           (b.err(s) for s in r.sources())) for b in r.bins()]),
            fmt="o", ms=3, color="k", label="ALEPH")
ax.step(edges, list(h.vals()) + [h.vals()[-1]], where="post", label="Pythia 8 (Monash)")
ax.set_yscale("log")
ax.set_xlabel(first)
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(out, "first.png"), dpi=120, metadata={"Software": None})
