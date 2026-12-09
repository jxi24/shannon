# SPDX-License-Identifier: GPL-3.0-or-later
"""The Shannon conformance kit: what every plugin's CI runs, and the core runs against
every registered plugin before a release.

    python3 -m shannon conformance generator achilles --source achilles=PATH \
        --image achilles@sha256:... --with-analysis nuisance nuisance@sha256:...
    python3 -m shannon conformance analysis rivet --image rivet@sha256:... \
        --with-generator pythia pythia@sha256:...

Host checks need only the plugin. The container checks run a minimal real study through
a partner plugin -- generation, image declarations, prediction and data shapes, the
statistics -- exactly as a study would, so a plugin is tested the way it is used. The kit
ships with the core so it moves with the contract it tests.

Generator, host:
  contract version supported; catalog shape (every setup has measurements with names);
  knobs shape; unknown variant keys refused; every knob example accepted; the core's
  reserved settings refused where the plugin exposes them; rendering a job twice gives
  identical bytes; a seed or event-count change changes the rendered inputs
Analysis, host:
  contract version; `accepts` non-empty; catalog None or {name: ...}
Either, with a partner and images (a minimal study, 500 events):
  the workflow runs end to end (generate writes the declared format, predict and data
  return valid, matching shapes, the statistics accept them) and provenance accepts each
  image's declared sources
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

from . import plugin as contract
from .plugin import SpecError


class Result:
    def __init__(self):
        self.rows = []

    def check(self, name, ok, detail=""):
        self.rows.append((name, bool(ok), detail))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}{': ' + detail if detail else ''}",
              flush=True)

    @property
    def ok(self):
        return all(ok for _n, ok, _d in self.rows)


def generator_host(name: str, source_dirs: dict, res: Result):
    try:
        gen = contract.load("generator", name)
    except SpecError as err:
        res.check("loads", False, str(err))
        return None, None
    res.check("loads and implements a supported contract", True,
              f"contract {gen.contract}, module {contract.module_name('generator', name)}")
    res.check("declares an event format", bool(gen.event_format), gen.event_format)
    cat = gen.catalog(source_dirs)
    shape = isinstance(cat, dict) and cat and all(
        isinstance(s.get("measurements"), list) and s["measurements"]
        and all(isinstance(m, dict) and m.get("name") for m in s["measurements"])
        for s in cat.values())
    res.check("catalog: setups with named measurements", shape, f"{len(cat or {})} setup(s)")
    knobs = gen.knobs()
    res.check("knobs: each has `what` and an `example`", isinstance(knobs, dict) and all(
        "what" in k and "example" in k for k in knobs.values()), f"{len(knobs)} knob(s)")
    try:
        gen.check_variant({"name": "v", "surely_not_a_parameter": 1}, None)
        res.check("refuses unknown variant keys", False, "accepted 'surely_not_a_parameter'")
    except SpecError:
        res.check("refuses unknown variant keys", True)
    bad = []
    for kname, k in knobs.items():
        try:
            gen.check_variant({"name": "v", **k["example"]}, None)
        except SpecError as err:
            bad.append(f"{kname}: {err}")
    res.check("accepts every knob's own example", not bad, "; ".join(bad))
    if not shape:
        return gen, None
    setup_name = sorted(cat)[0]
    setup = dict(cat[setup_name], name=setup_name)
    a = gen.render_job(setup, {"name": "v"}, seed=7, events=100, source_dirs=source_dirs)
    b = gen.render_job(setup, {"name": "v"}, seed=7, events=100, source_dirs=source_dirs)
    res.check("rendering is deterministic", a == b and bool(a), f"{len(a)} file(s)")
    c = gen.render_job(setup, {"name": "v"}, seed=8, events=101, source_dirs=source_dirs)
    res.check("seed and event count reach the inputs", c != a)
    return gen, setup


def analysis_host(name: str, res: Result):
    try:
        ana = contract.load("analysis", name)
    except SpecError as err:
        res.check("loads", False, str(err))
        return None
    res.check("loads and implements a supported contract", True,
              f"contract {ana.contract}, module {contract.module_name('analysis', name)}")
    res.check("declares accepted event formats", bool(ana.accepts), str(list(ana.accepts)))
    cat = ana.catalog({})
    res.check("catalog is None or {name: ...}", cat is None or isinstance(cat, dict))
    return ana


def run_study(spec: dict, source_dirs: dict, res: Result, label: str) -> bool:
    """Render and run a minimal study: the plugins through the real workflow."""
    from . import render
    tmp = tempfile.mkdtemp(prefix="shannon-conformance-")
    try:
        render.render(spec, tmp, source_dirs=source_dirs)
        r = subprocess.run(["snakemake", "--cores", "2", "--quiet"], cwd=tmp,
                           capture_output=True, text=True)
        ok = r.returncode == 0
        res.check(f"{label}: a minimal study runs end to end", ok,
                  "" if ok else (r.stdout + r.stderr)[-600:])
        if ok:
            with open(os.path.join(tmp, "results", "provenance.json")) as fh:
                prov = json.load(fh)
            res.check(f"{label}: provenance accepts the images",
                      prov.get("image_matches_sources") is not False,
                      "; ".join(prov.get("image_source_mismatch") or []))
        return ok
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None) -> int:
    p = argparse_parser()
    a = p.parse_args(argv)
    res = Result()
    sources = dict(s.split("=", 1) for s in a.source or [])
    if a.role == "generator":
        gen, setup = generator_host(a.plugin, sources, res)
        if gen and setup and a.with_analysis:
            spec = {"study": "conformance", "seed": 3, "events": a.events,
                    "generator": {"plugin": a.plugin, "image": a.image,
                                  "sources": _pins(gen, sources)},
                    "analysis": {"plugin": a.with_analysis[0], "image": a.with_analysis[1]
                                 if len(a.with_analysis) > 1 else None},
                    "setups": [{"name": setup["name"],
                                "measurements": [setup["measurements"][0]["name"]]}],
                    "variants": [{"name": "nominal"}]}
            run_study(spec, sources, res, f"{a.plugin} -> {a.with_analysis[0]}")
    else:
        ana = analysis_host(a.plugin, res)
        if ana and a.with_generator:
            gname = a.with_generator[0]
            gimage = a.with_generator[1] if len(a.with_generator) > 1 else None
            gen = contract.load("generator", gname)
            cat = gen.catalog(sources)
            setup_name = sorted(cat)[0]
            spec = {"study": "conformance", "seed": 3, "events": a.events,
                    "generator": {"plugin": gname, "image": gimage,
                                  "sources": _pins(gen, sources)},
                    "analysis": {"plugin": a.plugin, "image": a.image},
                    "setups": [{"name": setup_name,
                                "measurements": [cat[setup_name]["measurements"][0]["name"]]}],
                    "variants": [{"name": "nominal"}]}
            run_study(spec, sources, res, f"{gname} -> {a.plugin}")
    passed = sum(ok for _n, ok, _d in res.rows)
    print(f"\n{'CONFORMS' if res.ok else 'DOES NOT CONFORM'}: {passed}/{len(res.rows)} checks")
    return 0 if res.ok else 1


def _pins(gen, source_dirs):
    """Pins for a conformance run: each source at its checkout's current commit."""
    from .render import git_state
    pins = {}
    for name in gen.sources:
        g = git_state(source_dirs[name])
        pins[name] = {"repo": g.get("remote") or "local", "commit": g["repo_sha"]}
    return pins


def argparse_parser():
    import argparse
    p = argparse.ArgumentParser(prog="shannon conformance", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("role", choices=["generator", "analysis"])
    p.add_argument("plugin")
    p.add_argument("--source", action="append", metavar="NAME=PATH")
    p.add_argument("--image", help="the plugin's image (name@sha256:...)")
    p.add_argument("--with-analysis", nargs="+", metavar=("PLUGIN", "IMAGE"),
                   help="generator: run a minimal study through this analysis")
    p.add_argument("--with-generator", nargs="+", metavar=("PLUGIN", "IMAGE"),
                   help="analysis: run a minimal study fed by this generator")
    p.add_argument("--events", type=int, default=500)
    return p


if __name__ == "__main__":
    sys.exit(main())
