# SPDX-License-Identifier: GPL-3.0-or-later
"""Study specs: the one thing an agent (or a person) writes.

    study: fsi_ma_scan                 # [a-z0-9_]+
    question: >                        # the request, verbatim; goes in the report
      Does ...
    generator:                         # the event generator: plugin, image, pinned sources
      plugin: achilles                 # entry-point name, module path, or built-in
      image: ghcr.io/org/achilles@sha256:...
      sources: {achilles: {repo: https://github.com/AchillesGen/Achilles, commit: 565d6ae...}}
    analysis:                          # what bins the events and supplies the data
      plugin: nuisance
      image: ghcr.io/org/nuisance@sha256:...
    seed: 42
    events: 200000                     # per (variant, setup) generation
    reference: nominal
    setups:                            # names from the plugin's catalog ...
      - e12C_560
      - {name: MINERvA_numu_CH, measurements: [MINERvA_CC0pinp_STV_XSec_1Ddpt_nu]}
    variants:                          # name, description, and plugin parameters
      - name: nominal
      - {name: no_fsi, card: {Cascade/Run: false}}
    scan:                              # optional: a parameter grid, expanded into variants
      template: {settings: {"TimeShower:alphaSvalue": "{alphas}"}}
      parameters: {alphas: {from: 0.120, to: 0.150, points: 7}}   # or a list of values
      design: cartesian                # or one_at_a_time (with center: {p: v})
    inference:                         # optional: fixed before any result exists
      type: fit                        # fit (best fit + intervals) | exclusion
      method: surrogate                # grid | surrogate | hessian_profile
      measurements: all                # or a list of measurement names
      cl: [0.683, 0.95]

Everything after the spec -- inputs, seeds, workflow, statistics -- is a deterministic
function of the spec, the plugins' code and pinned sources, and the two images.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from dataclasses import dataclass
from typing import Any, Optional

import yaml

from .plugin import AnalysisPlugin, GeneratorPlugin, SpecError

_NAME = re.compile(r"^[a-z0-9][a-z0-9_]*$")
_TOP = {"study", "question", "generator", "analysis", "seed", "events", "reference",
        "setups", "variants", "scan", "inference"}
_ROLE_KEYS = {"plugin", "image", "sources"}
MAX_SCAN_POINTS = 400
_PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


@dataclass
class StudySpec:
    study: str
    question: str
    generator: dict     # {"plugin", "image", "sources"}
    analysis: dict      # {"plugin", "image", "sources"}
    seed: int
    events: int
    reference: str
    setups: list        # resolved catalog entries (dicts with "name", "measurements")
    variants: list      # explicit variants: "name", optional "description", plugin params
    scan: Optional[dict] = None        # normalized scan section, unexpanded
    scan_variants: tuple = ()          # the scan expanded into variants (not in to_dict)
    inference: Optional[dict] = None   # normalized inference section

    @property
    def all_variants(self) -> list:
        return list(self.variants) + list(self.scan_variants)

    def to_dict(self) -> dict:
        d = {"study": self.study, "question": self.question,
             "generator": copy.deepcopy(self.generator),
             "analysis": copy.deepcopy(self.analysis), "seed": self.seed,
             "events": self.events, "reference": self.reference,
             "setups": [{"name": s["name"],
                         "measurements": [m["name"] for m in s["measurements"]]}
                        for s in self.setups],
             "variants": copy.deepcopy(self.variants)}
        if self.scan:
            d["scan"] = copy.deepcopy(self.scan)
        if self.inference:
            d["inference"] = copy.deepcopy(self.inference)
        return d

    @property
    def n_jobs(self) -> int:
        return len(self.setups) * len(self.all_variants)

    def summary(self) -> str:
        n = sum(len(s["measurements"]) for s in self.setups)
        scan = f" ({len(self.scan_variants)} from the scan)" if self.scan_variants else ""
        return (f"study '{self.study}' ({self.generator['plugin']} -> "
                f"{self.analysis['plugin']}): {len(self.all_variants)} variant(s)"
                f"{scan} x "
                f"{len(self.setups)} setup(s) = {self.n_jobs} generation(s) of "
                f"{self.events:,} events; {n} measurement(s) per variant; reference "
                f"'{self.reference}'")


def _role(raw: dict, role: str, plugin) -> dict:
    sec = raw.get(role)
    if not isinstance(sec, dict) or not sec.get("plugin"):
        raise SpecError(f"`{role}:` needs at least `plugin:`")
    bad = set(sec) - _ROLE_KEYS
    if bad:
        raise SpecError(f"{role}: unknown key(s) {sorted(bad)}")
    image = sec.get("image")
    if plugin.needs_image and not image:
        raise SpecError(f"{role} plugin {sec['plugin']} runs in a container: give "
                        f"`{role}.image`, pinned by digest (name@sha256:...)")
    if image and "@sha256:" not in str(image):
        raise SpecError(f"{role}.image must be pinned by digest (name@sha256:...); a tag moves")
    sources = sec.get("sources") or {}
    for name in plugin.sources:
        src = sources.get(name) or {}
        if not src.get("repo") or not src.get("commit"):
            raise SpecError(f"{role} plugin {sec['plugin']} reads source '{name}': pin it as "
                            f"{role}.sources: {{{name}: {{repo: <url>, commit: <full sha>}}}}")
        if not re.fullmatch(r"[0-9a-f]{40}", str(src["commit"])):
            raise SpecError(f"{role}.sources.{name}.commit must be a full 40-hex commit sha")
    extra = set(sources) - set(plugin.sources)
    if extra:
        raise SpecError(f"{role} plugin {sec['plugin']} does not use source(s) {sorted(extra)}")
    return {"plugin": str(sec["plugin"]), "image": image, "sources": sources}


def parse_spec(raw: Any, generator: GeneratorPlugin, analysis: AnalysisPlugin,
               catalog: dict, analysis_catalog=None) -> StudySpec:
    """Validate a spec against its two plugins, the generator's setups and (when it
    lists them) the analysis tool's measurements."""
    if isinstance(raw, str):
        raw = yaml.safe_load(raw)
    if not isinstance(raw, dict):
        raise SpecError("spec must be a mapping")
    unknown = set(raw) - _TOP
    if unknown:
        raise SpecError(f"unknown top-level key(s): {sorted(unknown)}")
    study = str(raw.get("study", ""))
    if not _NAME.match(study):
        raise SpecError("study must match [a-z0-9][a-z0-9_]*")
    gen = _role(raw, "generator", generator)
    ana = _role(raw, "analysis", analysis)
    if generator.event_format not in analysis.accepts:
        raise SpecError(f"analysis {ana['plugin']} reads {list(analysis.accepts)}, but "
                        f"generator {gen['plugin']} writes '{generator.event_format}'")
    image = gen["image"]

    seed, events = raw.get("seed", 42), raw.get("events", 100000)
    if not isinstance(seed, int) or seed < 0:
        raise SpecError("seed must be a non-negative integer")
    if not isinstance(events, int) or events <= 0:
        raise SpecError("events must be a positive integer")

    setups = []
    for entry in raw.get("setups") or []:
        name, only = (entry, None) if isinstance(entry, str) else \
            (entry.get("name"), entry.get("measurements"))
        if name not in catalog:
            raise SpecError(f"unknown setup '{name}'; choose from {sorted(catalog)}")
        s = copy.deepcopy(catalog[name])
        s["name"] = name
        if only:
            have = {m["name"] for m in s["measurements"]}
            missing = sorted(set(only) - have)
            if missing:
                raise SpecError(f"setup '{name}' has no measurement(s) {missing}")
            s["measurements"] = [m for m in s["measurements"] if m["name"] in only]
        if analysis_catalog is not None:
            unknown_m = sorted({m["name"] for m in s["measurements"]} - set(analysis_catalog))
            if unknown_m:
                raise SpecError(f"setup '{name}': analysis {ana['plugin']} has no "
                                f"measurement(s) {unknown_m}")
        setups.append(s)
    if not setups:
        raise SpecError("at least one setup is required")
    if len({s["name"] for s in setups}) != len(setups):
        raise SpecError("a setup is listed twice")

    variants = []
    default = [] if raw.get("scan") else [{"name": "nominal"}]
    for v in raw.get("variants") or default:
        if not isinstance(v, dict) or not _NAME.match(str(v.get("name", ""))):
            raise SpecError(f"variant {v!r}: needs a name matching [a-z0-9][a-z0-9_]*")
        generator.check_variant(v, image)
        variants.append(copy.deepcopy(v))

    scan, scan_variants = None, []
    if raw.get("scan") is not None:
        scan, scan_variants = expand_scan(raw["scan"])
        for v in scan_variants:
            generator.check_variant({k: x for k, x in v.items() if k != "scan_point"}, image)
    every = variants + scan_variants
    if not every:
        raise SpecError("at least one variant (or a scan) is required")
    names = [v["name"] for v in every]
    if len(set(names)) != len(names):
        raise SpecError("variant names must be unique (scan points are named scan_NNN)")
    reference = raw.get("reference", names[0])
    if reference not in names:
        raise SpecError(f"reference '{reference}' is not a variant")

    measurements = [m["name"] for s in setups for m in s["measurements"]]
    inference = None
    if raw.get("inference") is not None:
        inference = check_inference(raw["inference"], scan, names, measurements)

    return StudySpec(study=study, question=str(raw.get("question", "")).strip(),
                     generator=gen, analysis=ana, seed=seed, events=events, reference=reference, setups=setups,
                     variants=variants, scan=scan, scan_variants=tuple(scan_variants),
                     inference=inference)


# ---------------------------------------------------------------------------
# Scans
# ---------------------------------------------------------------------------

def _values(name, spec) -> list:
    if isinstance(spec, list):
        vals = spec
    elif isinstance(spec, dict) and {"from", "to", "points"} <= set(spec):
        n = int(spec["points"])
        if n < 2:
            raise SpecError(f"scan parameter {name}: points must be >= 2")
        a, b = float(spec["from"]), float(spec["to"])
        vals = [a + (b - a) * i / (n - 1) for i in range(n)]
    else:
        raise SpecError(f"scan parameter {name}: give a list of values or "
                        "{from: a, to: b, points: n}")
    if not vals or not all(isinstance(v, (int, float)) and not isinstance(v, bool)
                           for v in vals):
        raise SpecError(f"scan parameter {name}: values must be numbers")
    vals = [float(f"{float(v):.12g}") for v in vals]   # stable text in every config
    if len(set(vals)) != len(vals):
        raise SpecError(f"scan parameter {name}: values repeat")
    return vals


def _fill(node, point):
    """Substitute {param} placeholders: a whole-string placeholder becomes the number."""
    if isinstance(node, dict):
        return {k: _fill(v, point) for k, v in node.items()}
    if isinstance(node, list):
        return [_fill(v, point) for v in node]
    if isinstance(node, str):
        m = _PLACEHOLDER.fullmatch(node)
        if m:
            return point[m.group(1)]
        return _PLACEHOLDER.sub(lambda mm: f"{point[mm.group(1)]:.12g}", node)
    return node


def _placeholders(node) -> set:
    if isinstance(node, dict):
        return set().union(*[_placeholders(v) for v in node.values()]) if node else set()
    if isinstance(node, list):
        return set().union(*[_placeholders(v) for v in node]) if node else set()
    return set(_PLACEHOLDER.findall(node)) if isinstance(node, str) else set()


def expand_scan(raw) -> tuple:
    """(normalized scan, [variants]) -- deterministic: same scan, same variants."""
    import itertools
    if not isinstance(raw, dict):
        raise SpecError("scan must be a mapping")
    bad = set(raw) - {"template", "parameters", "design", "center", "max_points"}
    if bad:
        raise SpecError(f"scan: unknown key(s) {sorted(bad)}")
    template = raw.get("template")
    params = raw.get("parameters")
    if not isinstance(template, dict) or not template:
        raise SpecError("scan.template: the variant parameters, with {param} placeholders")
    if not isinstance(params, dict) or not params:
        raise SpecError("scan.parameters: {name: values}")
    for name in params:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
            raise SpecError(f"scan parameter '{name}': use letters, digits and _")
    used = _placeholders(template)
    if used != set(params):
        raise SpecError(f"scan.template uses {sorted(used)} but parameters are "
                        f"{sorted(params)}: every parameter must appear, and only those")
    values = {n: _values(n, v) for n, v in params.items()}
    design = raw.get("design", "cartesian")
    names = list(values)
    if design == "cartesian":
        points = [dict(zip(names, combo)) for combo in itertools.product(*values.values())]
    elif design == "one_at_a_time":
        center = raw.get("center") or {}
        if set(center) != set(names):
            raise SpecError("scan.center: give a center value for every parameter")
        center = {n: float(f"{float(center[n]):.12g}") for n in names}
        points = [dict(center)]
        for n in names:
            points += [{**center, n: v} for v in values[n] if v != center[n]]
    else:
        raise SpecError("scan.design: cartesian or one_at_a_time")
    limit = int(raw.get("max_points", MAX_SCAN_POINTS))
    if len(points) > limit:
        raise SpecError(f"scan has {len(points)} points (> max_points {limit}); each is a "
                        "full generation per setup. Raise max_points deliberately if meant")
    variants = []
    for i, pt in enumerate(points):
        v = copy.deepcopy(_fill(template, pt))
        v.update({"name": f"scan_{i:03d}",
                  "description": ", ".join(f"{k} = {pt[k]:.6g}" for k in names),
                  "scan_point": pt})
        variants.append(v)
    norm = {"template": copy.deepcopy(template), "parameters": copy.deepcopy(params),
            "design": design}
    if design == "one_at_a_time":
        norm["center"] = copy.deepcopy(raw["center"])
    if "max_points" in raw:
        norm["max_points"] = limit
    return norm, variants


# ---------------------------------------------------------------------------
# Inference settings: fixed in the spec, before any result exists
# ---------------------------------------------------------------------------

INFERENCE_METHODS = ("grid", "surrogate", "hessian_profile")


def check_inference(raw, scan, variant_names, measurements) -> dict:
    if not isinstance(raw, dict):
        raise SpecError("inference must be a mapping")
    bad = set(raw) - {"type", "method", "parameters", "measurements", "cl", "relative_to",
                      "surrogate", "center", "directions", "prior"}
    if bad:
        raise SpecError(f"inference: unknown key(s) {sorted(bad)}")
    out = {"type": raw.get("type", "fit"), "method": raw.get("method", "surrogate")}
    if out["type"] not in ("fit", "exclusion"):
        raise SpecError("inference.type: fit or exclusion")
    if out["method"] not in INFERENCE_METHODS:
        raise SpecError(f"inference.method: one of {INFERENCE_METHODS}")
    ms = raw.get("measurements", "all")
    if ms != "all":
        missing = sorted(set(ms) - set(measurements))
        if missing:
            raise SpecError(f"inference.measurements: not in the study: {missing}")
    out["measurements"] = ms
    cl = raw.get("cl", [0.683, 0.95])
    if not cl or not all(isinstance(c, float) and 0 < c < 1 for c in cl):
        raise SpecError("inference.cl: confidence levels in (0, 1), e.g. [0.683, 0.95]")
    out["cl"] = list(cl)

    if out["method"] == "hessian_profile":
        center, dirs = raw.get("center"), raw.get("directions")
        if center not in variant_names:
            raise SpecError("inference.center: the variant at the centre (e.g. PDF member 0)")
        if not isinstance(dirs, dict) or not dirs:
            raise SpecError("inference.directions: {name: {plus: variant[, minus: variant]}}")
        for d, spec in dirs.items():
            for side in ("plus", "minus"):
                if side in (spec or {}) and spec[side] not in variant_names:
                    raise SpecError(f"inference.directions.{d}.{side}: no variant "
                                    f"'{spec[side]}'")
            if "plus" not in (spec or {}):
                raise SpecError(f"inference.directions.{d}: needs at least `plus`")
        prior = raw.get("prior", "gaussian")
        if prior not in ("gaussian", "none"):
            raise SpecError("inference.prior: gaussian (Hessian profiling) or none")
        out.update(center=center, directions=copy.deepcopy(dirs), prior=prior)
        return out

    if not scan:
        raise SpecError(f"inference.method {out['method']} needs a `scan`")
    params = raw.get("parameters", list(scan["parameters"]))
    if not params or set(params) - set(scan["parameters"]):
        raise SpecError(f"inference.parameters: a subset of the scan's {list(scan['parameters'])}")
    if len(params) > 2:
        raise SpecError("inference.parameters: at most 2 (profile the rest in separate studies)")
    out["parameters"] = list(params)
    if set(params) != set(scan["parameters"]):
        raise SpecError("inference.parameters must be all scan parameters (a parameter left "
                        "out would be silently fixed at whatever the grid holds)")
    rel = raw.get("relative_to", "best_fit")
    if rel != "best_fit" and rel not in variant_names:
        raise SpecError("inference.relative_to: best_fit, or the variant of the reference "
                        "hypothesis (e.g. the SM point)")
    out["relative_to"] = rel
    if out["method"] == "surrogate":
        sur = raw.get("surrogate") or {}
        order = int(sur.get("order", 2))
        boot = int(sur.get("bootstrap", 40))
        if order not in (1, 2, 3):
            raise SpecError("inference.surrogate.order: 1, 2 or 3")
        if boot < 0:
            raise SpecError("inference.surrogate.bootstrap: replicas for the MC-noise "
                            "uncertainty of the best fit (0 switches it off)")
        out["surrogate"] = {"order": order, "bootstrap": boot}
    return out


def job_seed(base: int, variant_index: int, setup_index: int) -> int:
    """An explicit, independent stream per (variant, setup), written into the config."""
    return base + 1000 * variant_index + setup_index


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def spec_sha256(spec: StudySpec) -> str:
    return hashlib.sha256(canonical_json(spec.to_dict()).encode()).hexdigest()
