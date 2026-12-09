# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic generator: Gaussian toy events, for testing the core. No image, no sources.

A variant's ``shift`` moves the toy distribution -- a fake physics effect. Pairs with
``synthetic_analysis``. The results say nothing about physics, and the report says so.
"""

from __future__ import annotations

import json

import numpy as np

from shannon.plugin import GeneratorPlugin, SpecError


class Plugin(GeneratorPlugin):
    name = "synthetic_generator"
    event_format = "synthetic-npz"
    events_ext = "npz"
    needs_image = False

    def catalog(self, source_dirs):
        return {f"toy_{k}": {"description": f"toy setup {k}",
                             "measurements": [{"name": f"toy_{k}_m{i}"} for i in range(2)]}
                for k in ("a", "b")}

    def knobs(self):
        return {"shift": {"what": "shift of the toy distribution", "example": {"shift": 0.03}}}

    def check_variant(self, variant, image):
        bad = set(variant) - {"name", "description", "shift"}
        if bad:
            raise SpecError(f"variant {variant['name']}: unknown key(s) {sorted(bad)}")

    def render_job(self, setup, variant, *, seed, events, source_dirs):
        return {"job.json": json.dumps({"shift": float(variant.get("shift", 0.0)),
                                        "seed": seed, "events": events}, indent=1,
                                       sort_keys=True) + "\n"}

    def generate(self, ctx):
        with open(ctx.path(f"{ctx.job['inputs']}/job.json")) as fh:
            job = json.load(fh)
        rng = np.random.default_rng(job["seed"])
        x = np.clip(rng.normal(0.5 + job["shift"], 0.18, size=job["events"]), 0.0, 0.999)
        w = rng.uniform(0.5, 1.5, size=x.size)
        with open(ctx.events, "wb") as fh:
            np.savez(fh, x=x, weights=w)
        return {"n_nonzero_trials": int(w.size)}

    def versions(self):
        return {"synthetic_generator": "1"}
