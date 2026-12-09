# SPDX-License-Identifier: GPL-3.0-or-later
"""NUISANCE as a Shannon ANALYSIS plugin (contract 1) -- incubator, community-maintained.

Bins NuHepMC events from any Shannon generator with NUISANCE3 (through the NUISANCE2
legacy record) and supplies NUISANCE's published data. Meant to move into the NUISANCE
repository once its team takes it on.

Reads from the event file itself (not from the generator's metadata): the NuHepMC
GenCrossSection attribute gives the cross section and the non-zero trial count the MC
covariance needs. From the generator's setup it takes `analysis_options`:
    xsec_divisor   per-atom cross section -> the sample's published convention
and per-measurement options: solid_angle, data_scale, may_be_empty (see the adapter).
"""

from __future__ import annotations

import json
import os
import sys

from shannon.plugin import AnalysisPlugin

HERE = os.path.dirname(os.path.abspath(__file__))


def _adapter():
    sys.path.insert(0, HERE)
    import nuisance_adapter
    return nuisance_adapter


class Plugin(AnalysisPlugin):
    name = "nuisance"
    contract = 1
    accepts = ("nuhepmc",)

    def predict(self, ctx):
        import numpy as np
        from shannon.stats import weighted_mc_covariance
        na = _adapter()
        ad = na.Nuisance3Adapter(workdir="/tmp")
        xsec, err, nonzero = na.read_gen_cross_section(ctx.events)
        divisor = float(ctx.analysis_options.get("xsec_divisor", 1))
        gen = na.GeneratedEvents(path=ctx.events, xsec_divisor=divisor,
                                 n_nonzero_trials=nonzero,
                                 rel_xsec_err=(err / xsec) if xsec else 0.0)
        ms = [dict(m) for m in ctx.setup["measurements"]]
        samples = ad.histogram_many(gen, ms)
        out = {}
        for m in ms:
            s = samples[m["name"]]
            if not s.bin_index.size:
                out[m["name"]] = {"empty": True, "may_be_empty": m.get("may_be_empty", "")}
                continue
            conv, how = self._response(ad, m, s.nbins, np)
            p = weighted_mc_covariance(s.bin_index, s.weights, s.nbins, nonzero,
                                       rel_xsec_err=gen.rel_xsec_err, response=conv)
            note = ("converted to published units by dividing by bin width: this NUISANCE "
                    "build lacks convert_event_rates, which is exact for a plain 1D "
                    "differential sample but not for a smeared or bin-indexed one"
                    if how == "bin_width_fallback" else None)
            out[m["name"]] = {**p.to_dict(), "selected_events": int(s.bin_index.size),
                              "conversion": how, **({"note": note} if note else {})}
        return {"measurements": out}

    @staticmethod
    def _response(ad, m, nbins, np):
        if m.get("solid_angle"):
            return ad.response_matrix(m, nbins), "solid_angle_bin_width"
        try:
            return ad.response_matrix(m, nbins), "convert_event_rates"
        except AttributeError as err:
            if "convert_event_rates" not in str(err):
                raise
        widths = np.asarray(list(ad._analysis(m["name"]).get_data()[0].binning.bin_sizes()),
                            dtype=float).reshape(-1)[:nbins]
        return (np.diag(np.divide(1.0, widths, out=np.zeros(nbins), where=widths != 0)),
                "bin_width_fallback")

    def data(self, ctx):
        ad = _adapter().Nuisance3Adapter(workdir="/tmp")
        out = {}
        for m in ctx.setup["measurements"]:
            t = ad.data_table(dict(m))
            out[m["name"]] = {"values": t.values.tolist(), "covariance": t.covariance.tolist(),
                              "edges": None if t.edges is None else t.edges.tolist()}
        return {"measurements": out}

    def versions(self):
        for path in ("/opt/nuisance-versions.json", "/etc/shannon/sources.json"):
            if os.path.exists(path):
                with open(path) as fh:
                    return {os.path.basename(path): json.load(fh)}
        return {}

    def environment_files(self):
        d = os.path.join(HERE, "docker")
        return {f: os.path.join(d, f) for f in ("Dockerfile", "conda-lock.txt")}
