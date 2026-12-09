# SPDX-License-Identifier: GPL-3.0-or-later
"""Pythia 8 as a Shannon GENERATOR plugin (contract 1) -- incubator, community-maintained.

Writes HepMC3 events (with the generated cross section on every event); any analysis that
accepts `hepmc3` (e.g. Rivet) bins them. Meant to move into Pythia's distribution once
its authors take it on.

Variant parameters:
    settings: {"Pythia:Key": value}   appended to the setup's command file, e.g.
                                      {"TimeShower:alphaSvalue": 0.125}
A misspelled key fails the run: Pythia's readFile refuses it and the plugin checks the log.
"""

from __future__ import annotations

import json
import os
import re
import subprocess

from shannon.plugin import GeneratorPlugin, SpecError

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVER = "/opt/env/bin/pythia-hepmc-run"
_KEY = re.compile(r"^[A-Za-z0-9]+:[A-Za-z0-9_]+$|^-?\d+:[A-Za-z0-9_]+$")

LEP1_Z = ["Beams:idA = 11", "Beams:idB = -11", "Beams:eCM = 91.2",
          "PDF:lepton = off", "WeakSingleBoson:ffbar2gmZ = on",
          "23:onMode = off", "23:onIfAny = 1 2 3 4 5"]

# Measurements are named by the analysis tool (here Rivet: ANALYSIS:histogram).
_ALEPH = ["d01-x01-y01", "d02-x01-y01", "d03-x01-y01", "d05-x01-y01", "d06-x01-y01",
          "d07-x01-y01", "d09-x01-y01", "d18-x01-y01"]
CATALOG = {
    "LEP1_Z_hadrons": {
        "description": "e+e- -> Z -> hadrons at sqrt(s) = 91.2 GeV",
        "commands": LEP1_Z,
        "measurements": [{"name": f"ALEPH_1996_I428072:{h}"} for h in _ALEPH],
    },
}


class Plugin(GeneratorPlugin):
    name = "pythia"
    contract = 1
    event_format = "hepmc3"
    events_ext = "hepmc"

    def catalog(self, source_dirs):
        return json.loads(json.dumps(CATALOG))

    def knobs(self):
        return {
            "settings: TimeShower:alphaSvalue": {
                "what": "alpha_s(mZ) in final-state showers (Monash: 0.1365)",
                "example": {"settings": {"TimeShower:alphaSvalue": 0.125}}},
            "settings: StringZ:aLund / StringZ:bLund": {
                "what": "Lund fragmentation function parameters",
                "example": {"settings": {"StringZ:aLund": 0.6}}},
            "settings: <any Pythia key>": {
                "what": "any Pythia 8 setting; unknown keys fail the run",
                "example": {"settings": {"StringPT:sigma": 0.3}}},
        }

    def check_variant(self, variant, image):
        bad = set(variant) - {"name", "description", "settings"}
        if bad:
            raise SpecError(f"variant {variant['name']}: unknown key(s) {sorted(bad)}")
        for k, v in (variant.get("settings") or {}).items():
            if not _KEY.match(str(k)):
                raise SpecError(f"variant {variant['name']}: '{k}' is not a Pythia setting key")
            if k.split(":")[0] in ("Random", "Beams", "Next", "Main"):
                raise SpecError(f"variant {variant['name']}: '{k}' is set by the study or the "
                                "setup, not by a variant")
            if not isinstance(v, (int, float, str, bool)):
                raise SpecError(f"variant {variant['name']}: {k} must be a scalar")

    def render_job(self, setup, variant, *, seed, events, source_dirs):
        def fmt(v):
            return ("on" if v else "off") if isinstance(v, bool) else str(v)
        lines = [f"! Shannon / pythia: setup {setup['name']}, variant {variant['name']}",
                 "! Do not edit: re-render from spec.yaml.", *setup["commands"]]
        lines += [f"{k} = {fmt(v)}" for k, v in sorted((variant.get("settings") or {}).items())]
        return {"settings.cmnd": "\n".join(lines) + "\n",
                "run.json": json.dumps({"seed": seed, "events": events}, indent=1,
                                       sort_keys=True) + "\n"}

    def physics_warnings(self, setups, variants, source_dirs):
        return [f"{v['name']} sets alphaS = {v['settings'][k]} outside 0.1-0.15"
                for v in variants for k in (v.get("settings") or {})
                if k.endswith("alphaSvalue") and not 0.1 <= float(v["settings"][k]) <= 0.15]

    def environment_files(self):
        d = os.path.join(HERE, "docker")
        return {f: os.path.join(d, f) for f in ("Dockerfile", "conda-lock.txt",
                                                "pythia-hepmc-run.cc")}

    def generate(self, ctx):
        inputs = ctx.path(ctx.job["inputs"])
        with open(os.path.join(inputs, "run.json")) as fh:
            run = json.load(fh)
        with open(ctx.log, "a") as lf:
            rc = subprocess.run([DRIVER, os.path.join(inputs, "settings.cmnd"),
                                 str(run["seed"]), str(run["events"]), ctx.events],
                                stdout=lf, stderr=subprocess.STDOUT).returncode
        with open(ctx.log) as fh:
            log = fh.read()
        if "unknown key" in log or "Error in Settings" in log:
            raise SystemExit(f"Pythia rejected a setting (see {ctx.log}); nothing was ignored")
        if rc != 0 or not os.path.exists(ctx.events):
            raise SystemExit(f"pythia-hepmc-run failed (rc={rc}); see {ctx.log}")
        m = re.search(r"SHANNON sigma_mb (\S+) (\S+) accepted (\d+)", log)
        return {"sigma_mb": float(m.group(1)), "sigma_err_mb": float(m.group(2)),
                "accepted": int(m.group(3))}

    def versions(self):
        lock = "/etc/shannon/conda-lock.txt"
        if os.path.exists(lock):
            with open(lock) as fh:
                return {"pythia8": next((l.rsplit("/", 1)[-1].split("-")[1] for l in fh
                                         if "/pythia8-" in l), None)}
        return {}
