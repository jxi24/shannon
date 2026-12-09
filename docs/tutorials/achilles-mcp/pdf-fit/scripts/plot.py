"""Pseudo-data, truth and the fit with its Hessian band (symmetric master formula)."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from toypdf import xuv  # noqa: E402

with open(os.environ["SHANNON_PARAMS"]) as fh:
    p = json.load(fh)["parameters"]
with open("results/steps/pseudodata/data.json") as fh:
    d = json.load(fh)
with open("results/steps/fit/fit.json") as fh:
    fit = json.load(fh)
n_val = p["valence_number"]
x = np.geomspace(min(d["x"]), max(d["x"]), 200)
central = xuv(x, fit["a"], fit["b"], n_val)
m = {e["name"]: xuv(x, e["a"], e["b"], n_val) for e in fit["hessian_members"]}
band = 0.5 * np.sqrt(sum((m[f"ev{i}+"] - m[f"ev{i}-"]) ** 2
                         for i in range(1, len(m) // 2 + 1)))
truth = xuv(x, p["truth_a"], p["truth_b"], n_val)
fig, (ax, rx) = plt.subplots(2, 1, figsize=(5, 4.8), sharex=True,
                             gridspec_kw={"height_ratios": [2, 1]})
ax.errorbar(d["x"], d["value"], yerr=d["error"], fmt="o", ms=3, color="k",
            label="pseudo-data")
ax.plot(x, truth, "--", color="gray", label="truth")
ax.plot(x, central, label=f"fit, $\\chi^2$/ndof = {fit['chi2_ndof']:.2f}")
ax.fill_between(x, central - band, central + band, alpha=0.3, label="Hessian band")
ax.set_ylabel("$x u_v(x)$")
ax.legend()
dx = np.array(d["x"])
dt = xuv(dx, p["truth_a"], p["truth_b"], n_val)
rx.errorbar(dx, np.array(d["value"]) / dt, yerr=np.array(d["error"]) / dt, fmt="o", ms=3,
            color="k")
rx.axhline(1, ls="--", color="gray")
rx.plot(x, central / truth)
rx.fill_between(x, (central - band) / truth, (central + band) / truth, alpha=0.3)
rx.set_xscale("log")
rx.set_xlabel("$x$")
rx.set_ylabel("ratio to truth")
fig.tight_layout()
fig.savefig(os.path.join(os.environ["SHANNON_OUT"], "pdf.png"), dpi=150)
