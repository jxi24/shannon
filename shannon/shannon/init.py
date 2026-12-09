# SPDX-License-Identifier: GPL-3.0-or-later
"""A starter spec from what the installed plugins know, for people not using an agent.

    python3 -m shannon init achilles --source achilles=PATH --card run.yml --out spec.yaml
    python3 -m shannon init pythia --setup LEP1_Z_hadrons

It fills in the generator's setups and their measurements, picks an analysis plugin that
reads the generator's event format, pins each source checkout at its current commit, and
lists the generator's knobs as commented-out example variants. What it cannot know is
left as TODO: the question, and the image digests (take them from the tool's release
notes; `shannon plan spec.yaml` refuses the spec until they are real).
"""

from __future__ import annotations

import argparse
import os
import sys

import yaml

from . import plugin as contract
from .plugin import SpecError


def _analysis_for(gen, wanted):
    names = [wanted] if wanted else contract.registered("analysis") + ["synthetic_analysis"]
    for name in names:
        try:
            ana = contract.load("analysis", name)
        except SpecError:
            if wanted:
                raise
            continue
        if gen.event_format in ana.accepts:
            return name, ana
        if wanted:
            raise SpecError(f"analysis '{name}' reads {list(ana.accepts)}, but generator "
                            f"'{gen.name}' writes {gen.event_format}")
    raise SpecError(f"no installed analysis plugin reads '{gen.event_format}' events: "
                    "install one (python3 -m shannon plugins) or name it with --analysis")


def _inline(obj) -> str:
    return yaml.safe_dump(obj, default_flow_style=True, width=1000, sort_keys=False).strip()


def starter(generator: str, *, analysis=None, setups=(), card=None, source_dirs=None,
            study="my_study", events=10000) -> str:
    source_dirs = source_dirs or {}
    gen = contract.load("generator", generator)
    aname, ana = _analysis_for(gen, analysis)
    cat = gen.catalog(source_dirs)
    chosen = list(setups)
    if card:
        want = os.path.normpath(card)
        chosen += [n for n, s in cat.items()
                   if s.get("card") and (os.path.normpath(s["card"]) == want
                                         or os.path.basename(s["card"]) == os.path.basename(want))
                   and n not in chosen]
        if not chosen:
            raise SpecError(f"no setup of '{generator}' uses the card '{card}'; setups: "
                            + ", ".join(sorted(cat)))
    for name in chosen:
        if name not in cat:
            raise SpecError(f"unknown setup '{name}'; setups: " + ", ".join(sorted(cat)))
    if not chosen:
        chosen = [sorted(cat)[0]]
        note = f"   # {len(cat)} available: python3 -m shannon catalog {generator}"
    else:
        note = ""

    def role(name, plug):
        lines = [f"  plugin: {name}"]
        if plug.needs_image:
            lines.append(f"  image: TODO-{name}@sha256:TODO   # the digest of the {name} "
                         "image for your release")
        pins = {}
        for src in plug.sources:
            if src in source_dirs:
                from .render import git_state
                g = git_state(source_dirs[src])
                pins[src] = {"repo": g.get("remote") or "TODO", "commit": g["repo_sha"]}
            else:
                pins[src] = {"repo": "TODO", "commit": "TODO (or give --source "
                             f"{src}=PATH to pin your checkout)"}
        if pins:
            lines.append("  sources:")
            lines += [f"    {k}: {_inline(v)}" for k, v in pins.items()]
        return "\n".join(lines)

    setup_lines = []
    for name in chosen:
        ms = [m["name"] for m in cat[name]["measurements"]]
        setup_lines.append(f"  - {_inline({'name': name, 'measurements': ms})}")
    knob_lines = []
    for i, (label, k) in enumerate(gen.knobs().items(), 1):
        knob_lines.append(f"  # {label}: {k['what']}")
        knob_lines.append(f"  # - {_inline({'name': f'variant_{i}', **k['example']})}")
    return "\n".join([
        f"# Starter spec written by `shannon init {generator}`. Next:",
        "#   python3 -m shannon plan   spec.yaml     # checks it and says what will run",
        "#   python3 -m shannon render spec.yaml --out study && cd study && snakemake --cores 4",
        f"study: {study}",
        "question: >",
        "  TODO: the physics question, and why these measurements answer it.",
        "generator:",
        role(generator, gen),
        "analysis:",
        role(aname, ana),
        "seed: 1",
        f"events: {events}",
        "reference: nominal",
        f"setups:{note}",
        *setup_lines,
        "variants:",
        "  - name: nominal            # the tool as shipped: always keep an unmodified reference",
        *(knob_lines or ["  # this generator declares no knobs"]),
        ""])


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="shannon init", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("generator")
    p.add_argument("--analysis")
    p.add_argument("--setup", action="append", default=[])
    p.add_argument("--card", help="pick the setup(s) that use this run card")
    p.add_argument("--source", action="append", default=[], metavar="NAME=PATH")
    p.add_argument("--study", default="my_study")
    p.add_argument("--events", type=int, default=10000)
    p.add_argument("--out", help="write here instead of printing")
    a = p.parse_args(argv)
    try:
        text = starter(a.generator, analysis=a.analysis, setups=a.setup, card=a.card,
                       source_dirs=dict(s.split("=", 1) for s in a.source),
                       study=a.study, events=a.events)
    except SpecError as err:
        print(f"shannon init: {err}", file=sys.stderr)
        return 1
    if a.out:
        if os.path.exists(a.out):
            print(f"shannon init: {a.out} exists; not overwriting", file=sys.stderr)
            return 1
        with open(a.out, "w") as fh:
            fh.write(text)
        print(f"wrote {a.out}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
