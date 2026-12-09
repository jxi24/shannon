# SPDX-License-Identifier: GPL-3.0-or-later
"""Rivet as a Shannon ANALYSIS plugin (contract 1) -- incubator, community-maintained.

Runs Rivet analyses over HepMC3 events from any Shannon generator and supplies Rivet's
reference data. Measurements are named `ANALYSIS:histogram` (e.g.
`ALEPH_1996_I428072:d03-x01-y01`); the Rivet path is `/ANALYSIS/histogram`. Meant to move
into Rivet's distribution once its authors take it on.

Data covariance: diagonal, each bin's error sources added in quadrature -- Rivet's
reference files give no bin-to-bin correlations, and every data table says so.
"""

from __future__ import annotations

import glob
import os
import subprocess

from shannon.plugin import AnalysisPlugin

HERE = os.path.dirname(os.path.abspath(__file__))
RIVET_SHARE = "/opt/env/share/Rivet"


def _split(name):
    ana, hist = name.split(":", 1)
    return ana, f"/{ana}/{hist}"


def _plot_labels(path):
    out, cur = {}, None
    with open(path) as fh:
        for raw in fh:
            line = raw[2:] if raw.startswith("# ") else raw  # Rivet 4 writes "# BEGIN PLOT"
            if line.startswith("BEGIN PLOT"):
                cur = line.split()[2]
                out[cur] = {}
            elif cur and "=" in line and line.split("=", 1)[0] in ("XLabel", "YLabel"):
                k, v = line.rstrip("\n").split("=", 1)
                out[cur][k] = v
    return out


class Plugin(AnalysisPlugin):
    name = "rivet"
    contract = 1
    accepts = ("hepmc3",)

    def predict(self, ctx):
        import numpy as np
        import yoda
        analyses = sorted({_split(m["name"])[0] for m in ctx.setup["measurements"]})
        out_yoda = ctx.events + ".yoda"
        cmd = ["rivet", "--quiet", "-o", out_yoda]
        for a in analyses:
            cmd += ["-a", a]
        r = subprocess.run(cmd + [ctx.events], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(out_yoda):
            raise SystemExit(f"rivet failed (rc={r.returncode}): {r.stderr[-800:]}")
        mc = yoda.read(out_yoda)
        os.remove(out_yoda)
        n = (ctx.meta or {}).get("accepted") or (ctx.meta or {}).get("events")
        out = {}
        for m in ctx.setup["measurements"]:
            h = mc.get(_split(m["name"])[1])
            if h is None:
                out[m["name"]] = {"empty": True, "may_be_empty": ""}
                continue
            out[m["name"]] = {"values": [float(x) for x in h.vals()],
                              "covariance": np.asarray(h.covarianceMatrix(),
                                                       dtype=float).tolist(),
                              "selected_events": n, "conversion": "rivet_finalize"}
        return {"measurements": out}

    def data(self, ctx):
        import numpy as np
        import yoda
        out, refs, plots = {}, {}, {}
        for m in ctx.setup["measurements"]:
            ana, path = _split(m["name"])
            if ana not in refs:
                refs[ana] = yoda.read(glob.glob(f"{RIVET_SHARE}/{ana}.yoda*")[0])
                plots[ana] = _plot_labels(glob.glob(f"{RIVET_SHARE}/{ana}.plot")[0])
            r = refs[ana]["/REF" + path]
            errs = [sum(max(abs(lo), abs(hi)) ** 2 for lo, hi in (b.err(s) for s in r.sources()))
                    for b in r.bins()]
            vals = [float(x) for x in r.vals()]
            edges = [float(x) for x in r.xEdges()]
            labels = plots[ana].get(path, {})
            out[m["name"]] = {"values": vals, "covariance": np.diag(errs).tolist(),
                              "edges": edges if len(edges) == len(vals) + 1 else None,
                              "xlabel": labels.get("XLabel"), "ylabel": labels.get("YLabel"),
                              "note": "data covariance is diagonal, each bin's error sources "
                                      f"({', '.join(r.sources())}) added in quadrature: the "
                                      "Rivet reference file gives no bin-to-bin correlations"}
        return {"measurements": out}

    def versions(self):
        try:
            return {"rivet": subprocess.run(["rivet", "--version"], capture_output=True,
                                            text=True, timeout=60).stdout.strip()}
        except OSError:
            return {}

    def environment_files(self):
        d = os.path.join(HERE, "docker")
        return {f: os.path.join(d, f) for f in ("Dockerfile", "conda-lock.txt")}
