# SPDX-License-Identifier: GPL-3.0-or-later
"""The Shannon plugin contract, version 1.

A study pairs ONE generator plugin with ONE analysis plugin. They never import each
other: events pass between them as a file in a standard format, in the study directory,
and each runs in its own container image (pinned by digest, no network).

Generator plugin (e.g. Achilles, GENIE, Pythia, Herwig) -- owned by the generator's team
    host:      catalog()  setups: beam/target configurations, each naming the
                          measurements it suits and any `analysis_options` for them
               knobs()    what a variant may change, with examples
               check_variant(v, image)  refuse what the tool would silently ignore
               render_job(setup, variant, seed, events, source_dirs) -> {path: text}
               physics_warnings(setups, variants, source_dirs) -> [str]
    container: generate(ctx)   write ctx.events in `event_format`; return metadata
               versions()

Analysis plugin (e.g. NUISANCE, Rivet) -- owned by the analysis tool's team
    host:      catalog()  {measurement name: {...}} or None if only known in the image
    container: predict(ctx)   events -> predictions  (format below)
               data(ctx)      published data         (format below)
               versions()

The two formats the core's statistics read:

    predictions {"measurements": {name: {"values": [n], "covariance": [[n x n]],
                                          "selected_events": int, "conversion": str,
                                          "note": str}            # optional keys
                                  | {"empty": true, "may_be_empty": reason}}}
    data        {"measurements": {name: {"values": [n], "covariance": [[n x n]],
                                          "edges": [n+1] | null, "xlabel", "ylabel",
                                          "note"}}}

Discovery: a plugin registers an entry point in its own packaging --
    [project.entry-points."shannon.generators"]  achilles = "achilles.shannon_plugin:Plugin"
    [project.entry-points."shannon.analyses"]    nuisance = "shannon_nuisance:Plugin"
so installing the tool makes `generator: {plugin: achilles}` work. A dotted module path
(`plugin: mypkg.myplugin`, whose module exposes `Plugin`) works too, and the core's own
`synthetic_generator` / `synthetic_analysis` are built in for tests.

Every plugin declares `contract = 1`. Each image declares the source commits it was
built from in /etc/shannon/sources.json; provenance requires them to match the pins.
"""

from __future__ import annotations

import importlib
import os
from dataclasses import dataclass, field
from typing import Optional

CONTRACT = 1
SUPPORTED_CONTRACTS = (1,)
IMAGE_SOURCES = "/etc/shannon/sources.json"
GROUPS = {"generator": "shannon.generators", "analysis": "shannon.analyses"}


class SpecError(ValueError):
    """A spec that cannot be rendered; the message says what to change."""


@dataclass
class JobContext:
    """What a container step gets. Paths are absolute inside the container."""
    study_dir: str
    config: dict
    job: Optional[dict] = None        # {"variant", "setup", "seed", "inputs"}
    setup: Optional[dict] = None      # the generator's setup entry, as in the config
    variant: Optional[dict] = None
    events: Optional[str] = None      # the event file
    meta: Optional[dict] = None       # generate()'s metadata (for predict)
    log: Optional[str] = None

    def path(self, rel: str) -> str:
        return os.path.join(self.study_dir, rel)

    @property
    def analysis_options(self) -> dict:
        """Options the generator's setup passes to the analysis, untouched by the core."""
        return (self.setup or {}).get("analysis_options") or {}


class _Plugin:
    name = "base"
    contract = CONTRACT
    #: host-side source trees this plugin reads (pinned as {repo, commit} in the spec)
    sources: tuple = ()
    #: False only for plugins that need no image (tests)
    needs_image = True

    def versions(self) -> dict:
        return {}

    def workflow_files(self, source_dirs: dict) -> dict:
        """{relative path inside the plugin's copied package: source path} to vendor."""
        return {}

    def environment_files(self) -> dict:
        """{name: path} of the image recipe and locks, copied into an exported bundle."""
        return {}


class GeneratorPlugin(_Plugin):
    role = "generator"
    #: what generate() writes: "hepmc3", "nuhepmc" (a HepMC3 convention), ...
    event_format = "hepmc3"
    #: file extension of the event files
    events_ext = "hepmc"

    def catalog(self, source_dirs: dict) -> dict:
        raise NotImplementedError

    def knobs(self) -> dict:
        return {}

    def check_variant(self, variant: dict, image: Optional[str]) -> None:
        """Raise SpecError for a variant this tool cannot honour."""

    def render_job(self, setup: dict, variant: dict, *, seed: int, events: int,
                   source_dirs: dict) -> dict:
        raise NotImplementedError

    def physics_warnings(self, setups: list, variants: list, source_dirs: dict) -> list:
        return []

    def generate(self, ctx: JobContext) -> dict:
        raise NotImplementedError


class AnalysisPlugin(_Plugin):
    role = "analysis"
    #: event formats predict() reads
    accepts: tuple = ("hepmc3",)

    def catalog(self, source_dirs: dict):
        """{measurement name: info}, or None when only the image knows its samples."""
        return None

    def predict(self, ctx: JobContext) -> dict:
        raise NotImplementedError

    def data(self, ctx: JobContext) -> dict:
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------

def _entry_point(role: str, name: str):
    from importlib.metadata import entry_points
    for ep in entry_points(group=GROUPS[role]):
        if ep.name == name:
            return ep.value.split(":")[0]
    return None


def module_name(role: str, name: str) -> str:
    """The module that provides a plugin: entry point, dotted path, or built-in."""
    ep = _entry_point(role, name)
    if ep:
        return ep
    if "." in name:
        return name
    return f"shannon.plugins.{name}"


def load(role: str, name: str):
    if role not in GROUPS:
        raise SpecError(f"unknown plugin role {role!r}")
    try:
        module = importlib.import_module(module_name(role, name))
    except ImportError as err:
        raise SpecError(f"{role} plugin '{name}' not found: install the tool that provides "
                        f"it (entry point group {GROUPS[role]}) or give a module path "
                        f"({err})") from err
    plugin = module.Plugin()
    want = GeneratorPlugin if role == "generator" else AnalysisPlugin
    if not isinstance(plugin, want):
        raise SpecError(f"'{name}' is not a Shannon {role} plugin")
    if getattr(plugin, "contract", None) not in SUPPORTED_CONTRACTS:
        raise SpecError(f"{role} plugin '{name}' implements contract "
                        f"{getattr(plugin, 'contract', None)}; this Shannon supports "
                        f"{SUPPORTED_CONTRACTS}")
    return plugin


def registered(role: str) -> list:
    from importlib.metadata import entry_points
    return sorted(ep.name for ep in entry_points(group=GROUPS[role]))


# ---------------------------------------------------------------------------
# Format checks
# ---------------------------------------------------------------------------

def validate_predictions(obj: dict) -> None:
    _validate(obj, "predictions", allow_empty=True)


def validate_data(obj: dict) -> None:
    _validate(obj, "data", allow_empty=False)


def _validate(obj, what: str, *, allow_empty: bool) -> None:
    if not isinstance(obj, dict) or not isinstance(obj.get("measurements"), dict):
        raise ValueError(f"{what}: expected {{'measurements': {{...}}}}")
    for name, m in obj["measurements"].items():
        if allow_empty and m.get("empty"):
            continue
        v, c = m.get("values"), m.get("covariance")
        if not isinstance(v, list) or not isinstance(c, list) or len(c) != len(v) \
                or any(len(row) != len(v) for row in c):
            raise ValueError(f"{what}: {name} needs n values and an n x n covariance")
        e = m.get("edges")
        if e is not None and len(e) != len(v) + 1:
            raise ValueError(f"{what}: {name} has {len(e)} edges for {len(v)} bins")
