# SPDX-License-Identifier: GPL-3.0-or-later
"""Render a spec into a self-contained Snakemake project.

Everything the workflow reads is written into the study directory and hashed into
study.lock.json: the spec, the expanded config (explicit per-job seeds), every input file
the generator plugin rendered, and a copy of the core and of BOTH plugins' code. Rendering
is a pure function of (spec, core code, plugin code, pinned sources): the same inputs give
byte-identical files, which is what verify relies on.
"""

from __future__ import annotations

import importlib
import json
import os
import subprocess
from typing import Optional

import yaml

from . import history
from .plugin import SpecError, load, module_name
from .spec import StudySpec, job_seed, parse_spec, sha256_file, spec_sha256

PKG = os.path.dirname(os.path.abspath(__file__))
CORE_FILES = ("__init__.py", "plugin.py", "spec.py", "stats.py", "history.py",
              "step.py", "analysis.py", "inference.py")
NOT_INPUTS = ("results", "logs", "paper")


def git_state(path: str, untracked: bool = False) -> dict:
    """{repo_sha, dirty} of the git checkout containing ``path`` (or unknown).

    ``untracked``: count untracked files under ``path`` as changes. Right for the
    framework (code missing from the commit is not citable); for a source tree only
    tracked files matter (build outputs and such are not inputs).
    """
    def git(*args):
        return subprocess.run(["git", "-C", path, *args], capture_output=True, text=True,
                              check=True).stdout.strip()
    try:
        sha = git("rev-parse", "HEAD")
        dirty = bool(git("status", "--porcelain",
                         "--untracked-files=" + ("all" if untracked else "no"), "--", path))
    except (OSError, subprocess.CalledProcessError):
        return {"repo_sha": "unknown", "dirty": None, "remote": None}
    try:  # a checkout without a remote is fine; it just has no URL to record
        url = git("config", "--get", "remote.origin.url")
    except subprocess.CalledProcessError:
        url = None
    return {"repo_sha": sha, "dirty": dirty, "remote": url or None}


def check_sources(sec: dict, plugin, source_dirs: dict) -> dict:
    """Each source a plugin pins must be a checkout of its pinned commit."""
    state = {}
    for name in plugin.sources:
        pin = sec["sources"][name]
        path = source_dirs.get(name)
        if not path or not os.path.isdir(path):
            raise SpecError(f"source '{name}' is needed on the host to render: pass its "
                            f"checkout (at commit {pin['commit'][:12]})")
        g = git_state(path)
        if g["repo_sha"] != pin["commit"]:
            raise SpecError(f"source '{name}' at {path} is at {g['repo_sha'][:12]}, but the "
                            f"spec pins {pin['commit'][:12]}")
        state[name] = {**pin, "dirty": g["dirty"]}
    return state


def _for_plugin(variant: dict) -> dict:
    """A variant as the plugin sees it: scan bookkeeping stays in the core."""
    return {k: v for k, v in variant.items() if k != "scan_point"}


def build_config(spec: StudySpec, gen) -> dict:
    jobs = {}
    for vi, var in enumerate(spec.all_variants):
        for si, setup in enumerate(spec.setups):
            jobs[f"{var['name']}/{setup['name']}"] = {
                "variant": var["name"], "setup": setup["name"],
                "seed": job_seed(spec.seed, vi, si),
                "inputs": f"inputs/{var['name']}/{setup['name']}"}
    return {"study": spec.study, "question": spec.question,
            "generator": {**spec.generator,
                          "module": module_name("generator", spec.generator["plugin"]),
                          "event_format": gen.event_format},
            "analysis": {**spec.analysis,
                         "module": module_name("analysis", spec.analysis["plugin"])},
            "events": spec.events, "seed": spec.seed, "reference": spec.reference,
            "events_ext": gen.events_ext,
            "variants": {v["name"]: v for v in spec.all_variants},
            "scan": None if not spec.scan else {
                "parameters": list(spec.scan["parameters"]),
                "points": {v["name"]: v["scan_point"] for v in spec.scan_variants}},
            "inference": spec.inference,
            "setups": {s["name"]: s for s in spec.setups}, "jobs": jobs}


def _plugin_files(role: str, name: str, plugin, source_dirs: dict) -> dict:
    """{path under the study: bytes} for one plugin's package (+ its vendored files)."""
    mod_name = module_name(role, name)
    if mod_name.startswith("shannon.plugins."):
        src = os.path.dirname(os.path.abspath(importlib.import_module(mod_name).__file__))
        dst = f"workflow/shannon/plugins/{mod_name.rsplit('.', 1)[1]}"
    else:  # a plugin from a tool or another package: copy its top-level package
        top = mod_name.split(".")[0]
        src = os.path.dirname(os.path.abspath(importlib.import_module(top).__file__))
        dst = f"workflow/{top}"
        own = os.path.dirname(os.path.abspath(importlib.import_module(mod_name).__file__))
        if top != mod_name and os.path.relpath(own, src) != ".":
            # a plugin inside a large tool package: copy only the plugin's own module dir
            # and the package __init__ chain down to it, not the whole tool
            files = {}
            parts = mod_name.split(".")
            for i in range(1, len(parts)):
                init = os.path.join(src, *parts[1:i], "__init__.py")
                if os.path.exists(init):
                    files[f"{dst}/{'/'.join(parts[1:i] + ['__init__.py'])}"] = \
                        _empty_init(init)
            sub = "/".join(parts[1:])
            files.update(_walk(own, f"{dst}/{sub}"))
            for rel, path in plugin.workflow_files(source_dirs).items():
                files[f"{dst}/{sub}/{rel}"] = _read(path)
            return files
    files = _walk(src, dst)
    for rel, path in plugin.workflow_files(source_dirs).items():
        files[f"{dst}/{rel}"] = _read(path)
    return files


def _read(path):
    with open(path, "rb") as fh:
        return fh.read()


def _empty_init(path):
    """A tool package's __init__ may import the whole tool; the study needs only a stub."""
    return b"# Placeholder written by shannon render: the plugin needs only its own module.\n"


def _walk(src: str, dst: str) -> dict:
    files = {}
    skip_dirs = {"__pycache__", "docker", "tests"}
    for root, dirs, names in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d not in skip_dirs)
        for n in sorted(names):
            if n.endswith((".pyc", ".cc")):
                continue
            rel = os.path.relpath(os.path.join(root, n), src)
            files[f"{dst}/{rel}"] = _read(os.path.join(root, n))
    return files


def _code_files(spec: StudySpec, gen, ana, source_dirs: dict) -> dict:
    """{path under the study: bytes} for the workflow, the core and both plugins."""
    files = {"workflow/Snakefile": _read(os.path.join(PKG, "workflow", "Snakefile")),
             "workflow/shannon/plugins/__init__.py": _read(os.path.join(PKG, "plugins",
                                                                        "__init__.py"))}
    for f in CORE_FILES:
        files[f"workflow/shannon/{f}"] = _read(os.path.join(PKG, f))
    files.update(_plugin_files("generator", spec.generator["plugin"], gen, source_dirs))
    files.update(_plugin_files("analysis", spec.analysis["plugin"], ana, source_dirs))
    return files


def _sync_file(path: str, data: bytes) -> None:
    if os.path.exists(path):
        with open(path, "rb") as fh:
            if fh.read() == data:
                return
    with open(path, "wb") as fh:
        fh.write(data)


def _sync(out: str, files: dict) -> None:
    """Make the rendered part of ``out`` exactly ``files``: write only what changed (so
    unchanged files keep their mtime and Snakemake reruns only what depends on a real
    change) and delete rendered files that no longer belong."""
    managed = ("inputs", "workflow", "config")
    for sub in managed:
        for root, _d, names in os.walk(os.path.join(out, sub), topdown=False):
            for n in names:
                rel = os.path.relpath(os.path.join(root, n), out)
                if rel not in files and "__pycache__" not in rel:
                    os.remove(os.path.join(root, n))
            if root != os.path.join(out, sub) and not os.listdir(root):
                os.rmdir(root)
    for rel, data in files.items():
        path = os.path.join(out, rel)
        if os.path.exists(path):
            with open(path, "rb") as fh:
                if fh.read() == data:
                    continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)


def lock_files(out: str) -> dict:
    files = {}
    for root, _dirs, names in os.walk(out):
        rel_root = os.path.relpath(root, out)
        top = rel_root.split(os.sep)[0]
        if rel_root == ".":      # at the top only the workflow manifest is locked
            names = [n for n in names if n == "manifest.json"]
        elif top in NOT_INPUTS or top.startswith(".") or "__pycache__" in rel_root:
            continue
        for n in sorted(names):
            rel = os.path.normpath(os.path.join(rel_root, n))
            if rel not in ("study.lock.json", history.FILE):
                files[rel] = sha256_file(os.path.join(out, rel))
    return dict(sorted(files.items()))


def plugin_manifest(config: dict) -> dict:
    """The deterministic workflow manifest of a generator/analysis study: every step that
    will run, with its environment, command and parameters, independent of any workflow
    engine. A pure function of the rendered configuration: no times, keys sorted."""
    gen_img = config["generator"].get("image") or "none"
    ana_img = config["analysis"].get("image") or "none"
    steps = []
    for key, job in config["jobs"].items():
        variant = {k: v for k, v in config["variants"][job["variant"]].items()
                   if k not in ("name", "description", "scan_point")}
        steps.append({"step": f"generate:{key}", "kind": "generate", "environment": gen_img,
                      "command": ["python3", "-m", "shannon.step", "generate", "--job", key],
                      "parameters": {"variant": variant, "seed": job["seed"],
                                     "events": config["events"]},
                      "inputs": job["inputs"], "network": "none"})
        steps.append({"step": f"predict:{key}", "kind": "select", "environment": ana_img,
                      "command": ["python3", "-m", "shannon.step", "predict", "--job", key],
                      "parameters": {}, "network": "none"})
    for setup in config["setups"]:
        steps.append({"step": f"data:{setup}", "kind": "other", "environment": ana_img,
                      "command": ["python3", "-m", "shannon.step", "data", "--setup", setup],
                      "parameters": {}, "network": "none"})
    tail = [("compare", "compare")] + ([("infer", "fit")] if config.get("inference") else []) \
        + [("provenance", "derive"), ("report", "plot")]
    for name, kind in tail:
        steps.append({"step": name, "kind": kind, "environment": ana_img,
                      "command": ["python3", "-m", "shannon.step", name],
                      "parameters": {"inference": config["inference"]} if name == "infer" else {},
                      "network": "none"})
    return {"hvr": "0.2", "manifest": 1, "mode": "plugin", "study": config["study"],
            "question": config["question"],
            "generator": {k: config["generator"].get(k) for k in ("plugin", "image", "sources")},
            "analysis": {k: config["analysis"].get(k) for k in ("plugin", "image", "sources")},
            "parameters": {"events": {"value": config["events"],
                                      "used_by": sorted(f"generate:{k}" for k in config["jobs"])},
                           "seed": {"value": config["seed"], "used_by": ["every generate step, "
                                    "offset by variant and setup"]},
                           "reference": {"value": config["reference"], "used_by": ["compare"]}},
            "measurements": {s: [m["name"] for m in v["measurements"]]
                             for s, v in config["setups"].items()},
            "steps": steps}


def _load(raw: dict, source_dirs: dict):
    for role in ("generator", "analysis"):
        if not isinstance(raw.get(role), dict) or not raw[role].get("plugin"):
            raise SpecError(f"`{role}:` needs at least `plugin:`")
    gen = load("generator", str(raw["generator"]["plugin"]))
    ana = load("analysis", str(raw["analysis"]["plugin"]))
    spec = parse_spec(raw, gen, ana, gen.catalog(source_dirs), ana.catalog(source_dirs))
    return gen, ana, spec


def render(raw_spec, out: str, *, source_dirs: Optional[dict] = None, force: bool = False,
           approved_by: Optional[str] = None, base_dir: Optional[str] = None) -> dict:
    """Render a spec into a study. `base_dir` is where a pipeline spec's scripts and
    input files are found (the spec file's directory)."""
    raw = yaml.safe_load(raw_spec) if isinstance(raw_spec, str) else raw_spec
    from . import pipeline
    if pipeline.is_pipeline(raw):
        return pipeline.render(raw, out, base_dir=base_dir or os.getcwd(), force=force,
                               approved_by=approved_by)
    source_dirs = source_dirs or {}
    gen, ana, spec = _load(raw, source_dirs)
    sources = {"generator": check_sources(spec.generator, gen, source_dirs),
               "analysis": check_sources(spec.analysis, ana, source_dirs)}

    out = os.path.abspath(out)
    if os.path.exists(out) and set(os.listdir(out)) - {history.FILE} and not force:
        raise SpecError(f"{out} is not empty (use force to replace the rendered inputs; "
                        "results/ and history are kept)")
    os.makedirs(out, exist_ok=True)

    files = {"spec.yaml": yaml.safe_dump(spec.to_dict(), sort_keys=False, width=88).encode()}
    config = build_config(spec, gen)
    files["config/config.yaml"] = yaml.safe_dump(config, sort_keys=False, width=88).encode()
    variants = {v["name"]: _for_plugin(v) for v in spec.all_variants}
    for job in config["jobs"].values():
        setup = config["setups"][job["setup"]]
        for rel, text in gen.render_job(setup, variants[job["variant"]], seed=job["seed"],
                                        events=spec.events, source_dirs=source_dirs).items():
            files[os.path.join(job["inputs"], rel)] = text.encode()
    files.update(_code_files(spec, gen, ana, source_dirs))
    files["manifest.json"] = (json.dumps(plugin_manifest(config), indent=1, sort_keys=True)
                              + "\n").encode()
    files["README.md"] = _read(os.path.join(PKG, "workflow", "STUDY_README.md"))
    _sync(out, files)

    framework = git_state(PKG, untracked=True)
    lock = {"schema": 3, "contract": 1, "spec_sha256": spec_sha256(spec),
            "generator": {"plugin": spec.generator["plugin"], "image": spec.generator["image"]},
            "analysis": {"plugin": spec.analysis["plugin"], "image": spec.analysis["image"]},
            "framework": framework, "sources": sources, "files": lock_files(out)}
    _sync_file(os.path.join(out, "study.lock.json"),
               (json.dumps(lock, indent=2, sort_keys=True) + "\n").encode())
    history.append(out, {"event": "render", "spec_sha256": lock["spec_sha256"],
                         "spec": spec.to_dict(),
                         "generator": lock["generator"], "analysis": lock["analysis"],
                         "framework_sha": framework["repo_sha"],
                         "framework_dirty": framework["dirty"],
                         "variants": [v["name"] for v in spec.variants],
                         "scan": spec.scan, "inference": spec.inference,
                         "setups": [s["name"] for s in spec.setups],
                         "approved_by": approved_by})
    return lock


def plan(raw_spec, *, source_dirs: Optional[dict] = None,
         base_dir: Optional[str] = None) -> str:
    """Validate and describe a spec without rendering: cost, inputs per variant, warnings."""
    import difflib
    raw = yaml.safe_load(raw_spec) if isinstance(raw_spec, str) else raw_spec
    from . import pipeline
    if pipeline.is_pipeline(raw):
        return pipeline.plan(raw, base_dir or os.getcwd())
    source_dirs = source_dirs or {}
    plugin, _ana, spec = _load(raw, source_dirs)
    lines = [spec.summary(), ""]
    every = spec.all_variants
    ref = _for_plugin(next(v for v in every if v["name"] == spec.reference))
    setup = spec.setups[0]
    base = plugin.render_job(setup, ref, seed=0, events=spec.events, source_dirs=source_dirs)
    shown = list(spec.variants) + list(spec.scan_variants[:3])
    if len(spec.scan_variants) > 3:
        lines.append(f"(input diffs shown for the first 3 of {len(spec.scan_variants)} scan "
                     "points)")
    if spec.inference:
        lines.append("inference (fixed now, before any result): "
                     + json.dumps(spec.inference, sort_keys=True))
    if any(v["name"] != spec.reference for v in shown):
        lines.append("input diffs are rendered with seed 0 so that only the variant's "
                     "changes show; each job gets its own seed at render time")
    lines.append("")
    for v in shown:
        if v["name"] == spec.reference:
            continue
        mine = plugin.render_job(setup, _for_plugin(v), seed=0, events=spec.events,
                                 source_dirs=source_dirs)
        lines.append(f"--- inputs of {v['name']} vs {spec.reference} ({setup['name']}):")
        for rel in sorted(set(base) | set(mine)):
            d = list(difflib.unified_diff(base.get(rel, "").splitlines(),
                                          mine.get(rel, "").splitlines(), rel, rel,
                                          lineterm="", n=1))
            lines += d
        lines.append("")
    lines += [f"WARNING: {w}" for w in plugin.physics_warnings(
        spec.setups, [_for_plugin(v) for v in every], source_dirs)]
    return "\n".join(lines)
