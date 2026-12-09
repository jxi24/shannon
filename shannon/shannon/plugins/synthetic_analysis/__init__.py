# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic analysis: bins ``synthetic_generator`` events against toy data (shift 0)."""

from __future__ import annotations

import numpy as np

from shannon.plugin import AnalysisPlugin

NBINS = 12
TOTAL = 2.0e5


class Plugin(AnalysisPlugin):
    name = "synthetic_analysis"
    accepts = ("synthetic-npz",)
    needs_image = False

    def catalog(self, source_dirs):
        return {f"toy_{k}_m{i}": {} for k in ("a", "b") for i in range(2)}

    def predict(self, ctx):
        from shannon.stats import weighted_mc_covariance
        with open(ctx.events, "rb") as fh:
            z = np.load(fh)
            x, w = z["x"], z["weights"]
        idx = np.digitize(x, np.linspace(0, 1, NBINS + 1)) - 1
        w = w * TOTAL / float(np.sum(w))
        out = {}
        for m in ctx.setup["measurements"]:
            p = weighted_mc_covariance(idx, w, NBINS, ctx.meta["n_nonzero_trials"])
            out[m["name"]] = {**p.to_dict(), "selected_events": int(x.size)}
        return {"measurements": out}

    def data(self, ctx):
        rng = np.random.default_rng(999)
        x = np.clip(rng.normal(0.5, 0.18, size=200000), 0.0, 0.999)
        w = rng.uniform(0.5, 1.5, size=x.size)
        v = np.bincount(np.digitize(x, np.linspace(0, 1, NBINS + 1)) - 1, weights=w,
                        minlength=NBINS)[:NBINS]
        v = v * TOTAL / float(np.sum(v))
        err = np.sqrt(np.maximum(v, 1.0)) * 0.05 + 0.02 * v
        return {"measurements": {m["name"]: {"values": v.tolist(),
                                             "covariance": np.diag(err ** 2).tolist(),
                                             "edges": np.linspace(0, 1, NBINS + 1).tolist(),
                                             "xlabel": "x"}
                                 for m in ctx.setup["measurements"]}}

    def versions(self):
        return {"synthetic_analysis": "1"}
