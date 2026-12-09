# SPDX-License-Identifier: GPL-3.0-or-later
"""A minimal Shannon GENERATOR plugin (contract 1): the skeleton to copy for your own tool.

It writes toy events in the core's `synthetic-npz` format so it pairs with the built-in
`synthetic_analysis` and runs with no image. A real plugin replaces three things:
  * `generate` runs your tool (inside its image) instead of drawing numbers;
  * `event_format` names a community format (hepmc3, nuhepmc, ...) an analysis accepts;
  * `needs_image` goes (it defaults to True) and the spec pins your image by digest.

Variant parameters:
    width: float   the toy distribution's width (the "physics" a variant changes)
"""

from __future__ import annotations

import json

import numpy as np

from shannon.plugin import GeneratorPlugin, SpecError

# What the study, not a variant, controls. Refuse them so a variant cannot move them.
RESERVED = {"seed", "events"}


class Plugin(GeneratorPlugin):
    name = "mytool"
    contract = 1
    event_format = "synthetic-npz"   # what generate() writes; the analysis must accept it
    events_ext = "npz"
    needs_image = False              # skeleton only: a real tool runs in a pinned image

    # -- host: planning and rendering (no compiled tool needed) ---------------------
    def catalog(self, source_dirs):
        """Setups (one generation each) and the measurements each serves. Measurement
        names are the analysis tool's names for them."""
        return {"toy_a": {"description": "toy setup a",
                          "measurements": [{"name": "toy_a_m0"}, {"name": "toy_a_m1"}]}}

    def knobs(self):
        """What a variant may change. The agent reads this through study_knobs."""
        return {"width": {"what": "width of the toy distribution (nominal 0.18)",
                          "example": {"width": 0.2}}}

    def check_variant(self, variant, image):
        """Refuse anything the tool would silently ignore: an unknown key, a reserved one,
        a value out of range. A refusal here is a spec error the agent must fix."""
        bad = set(variant) - {"name", "description", "width"}
        if bad & RESERVED:
            raise SpecError(f"variant {variant['name']}: {sorted(bad & RESERVED)} are set "
                            "by the study, not by a variant")
        if bad:
            raise SpecError(f"variant {variant['name']}: unknown key(s) {sorted(bad)}")
        if "width" in variant and not 0 < float(variant["width"]) < 1:
            raise SpecError(f"variant {variant['name']}: width must be in (0, 1)")

    def render_job(self, setup, variant, *, seed, events, source_dirs):
        """The tool's exact input files for one job. Must be deterministic: the same
        arguments give the same bytes (the conformance kit checks)."""
        job = {"width": float(variant.get("width", 0.18)), "seed": seed, "events": events}
        return {"job.json": json.dumps(job, indent=1, sort_keys=True) + "\n"}

    def physics_warnings(self, setups, variants, source_dirs):
        """Shown in study_plan before anything runs: say when a variant cannot matter."""
        return [f"{v['name']} sets width {v['width']}, which is the nominal value: it will "
                "match the reference up to MC noise"
                for v in variants if float(v.get("width", -1)) == 0.18]

    # -- container: runs inside the tool's image, without network -------------------
    def generate(self, ctx):
        with open(ctx.path(f"{ctx.job['inputs']}/job.json")) as fh:
            job = json.load(fh)
        rng = np.random.default_rng(job["seed"])
        x = np.clip(rng.normal(0.5, job["width"], size=job["events"]), 0.0, 0.999)
        w = np.ones_like(x)
        with open(ctx.events, "wb") as fh:
            np.savez(fh, x=x, weights=w)
        return {"n_nonzero_trials": int(w.size)}   # metadata recorded with the events

    def versions(self):
        return {"mytool": "0.1.0"}
