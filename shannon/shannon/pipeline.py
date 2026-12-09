# SPDX-License-Identifier: GPL-3.0-or-later
"""General pipelines: a study made of steps, for work that is not "one generator against
published data" -- theory calculations, selections and fits on open or collaboration
data, tunes, reinterpretation, custom figures.

    study: nlo_scale_variation
    question: How large is the scale uncertainty of the toy cross section?
    author: agent                 # who wrote this spec and the scripts: agent | human
    seed: 7
    environments:                 # name -> image by digest (or `none`: host, level 1 only)
      calc: ghcr.io/org/theory@sha256:...
    inputs:                       # files the steps read that no step produces
      - {path: data/measurement.csv, origin: external, source: "doi:10.17182/hepdata.1234"}
    steps:
      - name: predict             # [a-z0-9_]+
        kind: calculate           # HVR step kind (spec/hep-verifiable-record-0.1.md, 7.1)
        environment: calc
        run: scripts/predict.py   # copied into the study; runs with the study as cwd
        args: ["--order", "nlo"]
        outputs: [results/steps/predict/xsec.json]
      - name: compare
        kind: compare
        environment: calc
        run: scripts/compare.py
        inputs: [results/steps/predict/xsec.json, data/measurement.csv]
        outputs: [results/steps/compare/chi2.json, results/steps/compare/plot.png]

A large intermediate file (an event file) can be listed under `scratch:` as well as
`outputs:`: it is produced, hashed and used by later steps, but not deposited. A rerun
regenerates it and compares the hash.

Rules a step lives by: it reads only its declared inputs and code, writes only its
declared outputs (under results/steps/<name>/), and gets no network. A script receives
SHANNON_STEP, SHANNON_SEED and SHANNON_OUT in its environment. Everything a script
writes is a `derived` artifact: neither a person nor an agent edits it.

The rendered study is run with `snakemake --cores N`, exported, verified and rerun
exactly like a plugin study; numbers reach the paper through `shannon tex`.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from typing import Optional

import yaml

from . import history
from .plugin import SpecError

KINDS = ("generate", "shower", "simulate", "reconstruct", "select", "calculate", "compare",
         "fit", "unfold", "derive", "plot", "check", "other")
PURPOSES = ("exploratory", "publication", "decision")
ORIGINS = ("agent", "human", "external")
RESERVED = ("results", "workflow", "config", "inputs", "paper", "logs")
_TOP = {"study", "question", "purpose", "author", "seed", "parameters", "environments",
        "inputs", "steps"}
_STEP = {"name", "kind", "environment", "run", "code", "args", "inputs", "outputs", "scratch", "seed",
         "deterministic", "origin", "description", "expect", "uses"}
_PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
#: literals too common in code to be evidence of a hard-coded parameter
_COMMON = {0.0, 1.0, 2.0, -1.0, 0.5, 10.0, 100.0}
_NAME = re.compile(r"^[a-z0-9][a-z0-9_]*$")
_DIGEST = re.compile(r"^[^\s@]+@sha256:[0-9a-f]{64}$")
PKG = os.path.dirname(os.path.abspath(__file__))
WORKFLOW_FILES = {"workflow/Snakefile": os.path.join("workflow", "Snakefile.pipeline"),
                  "workflow/shannon/__init__.py": "__init__.py",
                  "workflow/shannon/pipeline_step.py": "pipeline_step.py",
                  "workflow/shannon/history.py": "history.py"}


def is_pipeline(raw) -> bool:
    return isinstance(raw, dict) and "steps" in raw and "generator" not in raw


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _rel(path, what: str) -> str:
    """A safe path relative to the study: no escape, not in a directory shannon owns."""
    p = os.path.normpath(str(path))
    if os.path.isabs(p) or p.startswith("..") or p == ".":
        raise SpecError(f"{what} '{path}' must be a relative path inside the study")
    return p.replace(os.sep, "/")


def _author_file(path, what: str, base_dir: str) -> str:
    p = _rel(path, what)
    if p.split("/")[0] in RESERVED:
        raise SpecError(f"{what} '{p}' is inside '{p.split('/')[0]}/', which shannon manages; "
                        "put it elsewhere (e.g. scripts/, data/)")
    if not os.path.isfile(os.path.join(base_dir, p)):
        raise SpecError(f"{what} '{p}' does not exist next to the spec ({base_dir})")
    return p


def parse(raw, base_dir: str) -> dict:
    """Validate a pipeline spec; return it normalised (defaults filled, hashes added)."""
    if not isinstance(raw, dict):
        raise SpecError("spec must be a mapping")
    unknown = set(raw) - _TOP
    if unknown:
        raise SpecError(f"unknown top-level key(s) in a pipeline spec: {sorted(unknown)}")
    study = str(raw.get("study", ""))
    if not _NAME.match(study):
        raise SpecError("study must match [a-z0-9][a-z0-9_]*")
    author = raw.get("author", "agent")
    if author not in ("agent", "human"):
        raise SpecError("author must be `agent` or `human`: who wrote this spec and its scripts")
    seed = raw.get("seed", 1)
    if not isinstance(seed, int) or seed < 0:
        raise SpecError("seed must be a non-negative integer")
    purpose = raw.get("purpose", "exploratory")
    if purpose not in PURPOSES:
        raise SpecError(f"purpose must be one of {PURPOSES}: what the result will be used "
                        "for decides how much evidence the record must carry")

    params = {}
    for name, value in (raw.get("parameters") or {}).items():
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", str(name)):
            raise SpecError(f"parameter '{name}': names are letters, digits and _")
        ok = isinstance(value, (int, float, str, bool)) or (
            isinstance(value, list) and all(isinstance(x, (int, float, str, bool)) for x in value))
        if not ok:
            raise SpecError(f"parameter '{name}': a number, a string, or a list of them")
        params[str(name)] = value
    used_params = set()

    envs = {}
    for name, image in (raw.get("environments") or {}).items():
        if isinstance(image, dict):
            image = image.get("image")
        if image in (None, "none"):
            envs[str(name)] = None
        elif _DIGEST.match(str(image)):
            envs[str(name)] = str(image)
        else:
            raise SpecError(f"environment '{name}': give the image by digest "
                            "(name@sha256:...), or `none` to run on the host")

    inputs = {}
    for entry in raw.get("inputs") or []:
        if isinstance(entry, str):
            entry = {"path": entry}
        path = _author_file(entry.get("path"), "input", base_dir)
        origin = entry.get("origin", author)
        if origin not in ORIGINS:
            raise SpecError(f"input '{path}': origin must be one of {ORIGINS}")
        if origin == "external" and not entry.get("source"):
            raise SpecError(f"input '{path}': an external input needs `source` (DOI or URL)")
        if path in inputs:
            raise SpecError(f"input '{path}' is listed twice")
        inputs[path] = {"origin": origin, "source": entry.get("source"),
                        "description": entry.get("description"),
                        "sha256": sha256_file(os.path.join(base_dir, path))}

    steps, order, produced, code_files = {}, [], {}, {}
    if not isinstance(raw.get("steps"), list) or not raw["steps"]:
        raise SpecError("`steps:` must be a non-empty list")
    for i, s in enumerate(raw["steps"]):
        if not isinstance(s, dict) or not _NAME.match(str(s.get("name", ""))):
            raise SpecError(f"step {i + 1}: needs a name matching [a-z0-9][a-z0-9_]*")
        name = s["name"]
        bad = set(s) - _STEP
        if bad:
            raise SpecError(f"step {name}: unknown key(s) {sorted(bad)}")
        if name in steps:
            raise SpecError(f"step '{name}' is defined twice")
        kind = s.get("kind", "other")
        if kind not in KINDS:
            raise SpecError(f"step {name}: kind '{kind}' is not one of {KINDS}")
        env = s.get("environment")
        if env is None and len(envs) == 1:
            env = next(iter(envs))
        if env not in envs:
            raise SpecError(f"step {name}: environment '{env}' is not defined under "
                            f"`environments:` ({sorted(envs) or 'none defined'})")
        if not s.get("run"):
            raise SpecError(f"step {name}: needs `run:` (the script it executes)")
        origin = s.get("origin", author)
        if origin not in ("agent", "human"):
            raise SpecError(f"step {name}: origin must be `agent` or `human`")
        code = [_author_file(s["run"], f"step {name}: script", base_dir)] + \
               [_author_file(c, f"step {name}: code file", base_dir) for c in s.get("code") or []]
        for c in code:
            code_files.setdefault(c, origin)
        template = s.get("args") or []
        if not isinstance(template, list):
            raise SpecError(f"step {name}: args must be a list")
        uses = list(s.get("uses") or [])
        args = []
        for a in template:
            a = str(a)
            for ph in _PLACEHOLDER.findall(a):
                if ph not in uses:
                    uses.append(ph)
            if not _PLACEHOLDER.search(a):
                try:
                    float(a)
                except ValueError:
                    pass
                else:
                    raise SpecError(
                        f"step {name}: the argument '{a}' is a number typed into one step. "
                        "Declare it once under `parameters:` and pass it as '{its_name}', "
                        "so every step that needs it gets the same value")
            args.append(a)
        unknown_p = sorted(set(uses) - set(params))
        if unknown_p:
            raise SpecError(f"step {name}: parameter(s) {unknown_p} are not declared under "
                            f"`parameters:` ({sorted(params) or 'none declared'})")
        uses = sorted(set(uses))
        used_params.update(uses)

        def fill(text):
            return _PLACEHOLDER.sub(lambda m: json.dumps(params[m.group(1)])
                                    if not isinstance(params[m.group(1)], str)
                                    else params[m.group(1)], text)
        template, args = args, [fill(a) for a in args]
        ins = []
        for p in s.get("inputs") or []:
            p = _rel(p, f"step {name}: input")
            if p in produced:
                pass
            elif p in inputs:
                pass
            elif p.startswith("results/"):
                raise SpecError(f"step {name}: input '{p}' is not an output of an earlier "
                                "step (steps run in the order listed)")
            else:
                raise SpecError(f"step {name}: input '{p}' is neither an earlier step's "
                                "output nor listed under `inputs:`")
            ins.append(p)
        outs = []
        for p in s.get("outputs") or []:
            p = _rel(p, f"step {name}: output")
            if not p.startswith(f"results/steps/{name}/") or p.endswith("/step.json"):
                raise SpecError(f"step {name}: output '{p}' must be under "
                                f"results/steps/{name}/ (and not named step.json)")
            if p in produced:
                raise SpecError(f"output '{p}' is written by two steps")
            outs.append(p)
        if not outs:
            raise SpecError(f"step {name}: needs at least one output")
        scratch = [_rel(p, f"step {name}: scratch") for p in s.get("scratch") or []]
        if set(scratch) - set(outs):
            raise SpecError(f"step {name}: scratch file(s) {sorted(set(scratch) - set(outs))} "
                            "must also be listed under outputs")
        for p in outs:
            produced[p] = name
        expect = s.get("expect")
        if kind == "check":
            if not str(expect or "").strip():
                raise SpecError(f"step {name}: a check needs `expect:` -- what must hold, "
                                "stated before it runs")
            if f"results/steps/{name}/check.json" not in outs:
                raise SpecError(f"step {name}: a check writes results/steps/{name}/check.json "
                                '({"passed": true|false, "observed": ...}); list it under outputs')
        elif expect is not None:
            raise SpecError(f"step {name}: `expect` is only for steps of kind `check`")
        step_seed = s.get("seed", seed + i)
        if not isinstance(step_seed, int) or step_seed < 0:
            raise SpecError(f"step {name}: seed must be a non-negative integer")
        steps[name] = {"kind": kind, "environment": env, "run": code[0], "code": code,
                       "args": args, "args_template": template, "uses": uses, "inputs": ins, "outputs": outs,
                       "scratch": scratch, "seed": step_seed, "deterministic": bool(s.get("deterministic", True)),
                       "origin": origin, "description": s.get("description"),
                       "expect": str(expect).strip() if expect else None}
        order.append(name)

    unused = sorted(set(inputs) - {p for s in steps.values() for p in s["inputs"]})
    if unused:
        raise SpecError(f"input(s) no step reads: {unused}")
    idle = sorted(set(params) - used_params)
    if idle:
        raise SpecError(f"parameter(s) {idle} are declared but no step uses them (list them "
                        "under a step's `uses:` or pass them in its args as '{name}')")
    return {"mode": "pipeline", "study": study, "question": str(raw.get("question", "")).strip(),
            "purpose": purpose, "author": author, "parameters": params, "seed": seed, "environments": envs, "inputs": inputs,
            "steps": steps, "order": order,
            "code": {p: {"origin": o, "sha256": None} for p, o in sorted(code_files.items())}}


def step_config(spec: dict, name: str) -> dict:
    s = spec["steps"][name]
    return {"step": name, "parameters": {n: spec["parameters"][n] for n in s["uses"]},
            **{k: s[k] for k in ("kind", "run", "args", "seed", "inputs",
                                               "outputs", "scratch", "deterministic",
                                               "expect")},
            "environment": spec["environments"][s["environment"]],
            "code": {p: spec["code"][p]["sha256"] for p in s["code"]},
            "declared_inputs": {p: spec["inputs"][p]["sha256"] for p in s["inputs"]
                                if p in spec["inputs"]}}


def command(step: dict) -> list:
    """The argument list a step runs, as recorded in the manifest and in step.json."""
    ext = os.path.splitext(step["run"])[1]
    head = ["python3", step["run"]] if ext == ".py" else ["sh", step["run"]] if ext == ".sh" \
        else [f"./{step['run']}"]
    return head + list(step["args"])


def _literals(path: str) -> set:
    """Numeric literals in a script (Python by its tokenizer, anything else by pattern)."""
    import tokenize
    out = set()
    try:
        if path.endswith(".py"):
            with open(path, "rb") as fh:
                for tok in tokenize.tokenize(fh.readline):
                    if tok.type == tokenize.NUMBER:
                        try:
                            out.add(float(tok.string.replace("_", "")))
                        except ValueError:
                            pass
        else:
            with open(path, encoding="utf-8", errors="replace") as fh:
                for m in re.finditer(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?![\w.])",
                                     fh.read()):
                    out.add(float(m.group(0)))
    except (OSError, SyntaxError, tokenize.TokenError):
        pass
    return out


def hardcoded(spec: dict, base_dir: str) -> list:
    """Scripts that contain, as a literal, the value of a parameter their step was not
    given. Such a step keeps the old value when the parameter changes: the inconsistency
    between steps that a single parameter table exists to prevent."""
    numeric = {n: float(v) for n, v in spec["parameters"].items()
               if isinstance(v, (int, float)) and not isinstance(v, bool)
               and float(v) not in _COMMON}
    found = []
    for name in spec["order"]:
        s = spec["steps"][name]
        for rel in s["code"]:
            lits = _literals(os.path.join(base_dir, rel))
            for pname, value in sorted(numeric.items()):
                if value in lits and pname not in s["uses"]:
                    found.append({"step": name, "file": rel, "parameter": pname,
                                  "value": spec["parameters"][pname]})
    return found


def manifest(spec: dict, base_dir: str) -> dict:
    """The deterministic workflow manifest: everything needed to execute the study, in a
    form that does not depend on any workflow engine. It is a pure function of the spec
    and the files it names: no times, no host names, keys sorted."""
    use = {n: sorted(s for s in spec["order"] if n in spec["steps"][s]["uses"])
           for n in spec["parameters"]}
    return {
        "hvr": "0.2", "manifest": 1, "study": spec["study"], "purpose": spec["purpose"],
        "question": spec["question"],
        "parameters": {n: {"value": v, "used_by": use[n]}
                       for n, v in sorted(spec["parameters"].items())},
        "environments": {n: img or "none" for n, img in sorted(spec["environments"].items())},
        "inputs": {p: {"sha256": i["sha256"], "origin": i["origin"],
                       **({"source": i["source"]} if i["source"] else {})}
                   for p, i in sorted(spec["inputs"].items())},
        "steps": [{**step_config(spec, n), "environment_name": spec["steps"][n]["environment"],
                   "command": command(spec["steps"][n]), "network": "none"}
                  for n in spec["order"]],
        "hardcoded_parameters": hardcoded(spec, base_dir)}


def canonical(spec: dict) -> str:
    return json.dumps(spec, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def spec_sha256(spec: dict) -> str:
    return hashlib.sha256(canonical(spec).encode()).hexdigest()


def to_spec_yaml(spec: dict) -> str:
    """The normalised spec in the form a person writes it (round-trips through parse)."""
    out = {"study": spec["study"], "question": spec["question"],
           "purpose": spec["purpose"], "author": spec["author"],
           "parameters": spec["parameters"],
           "seed": spec["seed"],
           "environments": {k: v or "none" for k, v in spec["environments"].items()},
           "inputs": [{"path": p, "origin": i["origin"],
                       **({"source": i["source"]} if i["source"] else {}),
                       **({"description": i["description"]} if i["description"] else {})}
                      for p, i in spec["inputs"].items()],
           "steps": [{"name": n, "kind": s["kind"], "environment": s["environment"],
                      "run": s["run"],
                      **({"code": s["code"][1:]} if len(s["code"]) > 1 else {}),
                      **({"args": s["args_template"]} if s["args_template"] else {}),
                      **({"uses": s["uses"]} if s["uses"] else {}),
                      **({"inputs": s["inputs"]} if s["inputs"] else {}),
                      "outputs": s["outputs"],
                      **({"scratch": s["scratch"]} if s["scratch"] else {}),
                      "seed": s["seed"],
                      "deterministic": s["deterministic"], "origin": s["origin"],
                      **({"description": s["description"]} if s["description"] else {}),
                      **({"expect": s["expect"]} if s["expect"] else {})}
                     for n, s in ((n, spec["steps"][n]) for n in spec["order"])]}
    if not out["inputs"]:
        del out["inputs"]
    if not out["parameters"]:
        del out["parameters"]
    return yaml.safe_dump(out, sort_keys=False, width=88)


def summary_line(spec: dict) -> str:
    envs = {e or "host" for e in spec["environments"].values()}
    return (f"pipeline study '{spec['study']}': {len(spec['order'])} step(s) "
            f"({' -> '.join(spec['order'])}); {len(spec['inputs'])} declared input file(s); "
            f"{len(envs)} environment(s)")


def plan(raw, base_dir: str) -> str:
    spec = parse(raw, base_dir)
    lines = [summary_line(spec), ""]
    for n in spec["order"]:
        s = spec["steps"][n]
        lines.append(f"{n} [{s['kind']}] in {spec['environments'][s['environment']] or 'host'}: "
                     f"{s['run']} {' '.join(s['args'])}".rstrip())
        lines.append(f"    reads  {', '.join(s['inputs']) or '(nothing)'}")
        lines.append(f"    writes {', '.join(s['outputs'])}")
    if spec["parameters"]:
        lines += ["", "parameters (declared once; every step gets its values from here):"]
        for n, v in sorted(spec["parameters"].items()):
            users = [s for s in spec["order"] if n in spec["steps"][s]["uses"]]
            lines.append(f"    {n} = {json.dumps(v)}   used by {', '.join(users)}")
    for h in hardcoded(spec, base_dir):
        lines += ["", f"WARNING: {h['file']} (step {h['step']}) contains the literal "
                      f"{json.dumps(h['value'])}, the value of parameter `{h['parameter']}`, "
                      "which that step is not given. If the parameter changes, this step "
                      f"will keep the old value: add `{h['parameter']}` to its `uses:` and "
                      "read it from SHANNON_PARAMS"]
    host = sorted(n for n in spec["order"]
                  if spec["environments"][spec["steps"][n]["environment"]] is None)
    if host:
        lines += ["", f"WARNING: step(s) {host} run on the host (`none`): not pinned, so this "
                      "study cannot go beyond level 1"]
    return "\n".join(lines)


def render(raw, out: str, *, base_dir: str, force: bool = False,
           approved_by: Optional[str] = None) -> dict:
    from .render import _sync, _sync_file, git_state, lock_files
    spec = parse(raw, base_dir)
    out = os.path.abspath(out)
    if os.path.exists(out) and set(os.listdir(out)) - {history.FILE} and not force \
            and os.path.abspath(base_dir) != out:
        raise SpecError(f"{out} is not empty (use force to replace the rendered inputs; "
                        "results/ and history are kept)")
    os.makedirs(out, exist_ok=True)

    def read(p):
        with open(p, "rb") as fh:
            return fh.read()

    files = {"spec.yaml": to_spec_yaml(spec).encode()}
    for rel in list(spec["code"]) + list(spec["inputs"]):
        files[rel] = read(os.path.join(base_dir, rel))
    for rel in spec["code"]:
        spec["code"][rel]["sha256"] = hashlib.sha256(files[rel]).hexdigest()
    # JSON is YAML: the same file configures snakemake and is read by the step runner
    # inside an image that need not have a YAML library.
    files["config/config.yaml"] = (json.dumps(spec, indent=1, sort_keys=True) + "\n").encode()
    # One file per step holding everything that step's result depends on besides its
    # inputs and code. It is an input of the step's rule, so changing a step's arguments,
    # seed or environment reruns exactly that step, and the step records its hash.
    for name in spec["order"]:
        files[f"config/steps/{name}.json"] = (json.dumps(step_config(spec, name), indent=1,
                                                         sort_keys=True) + "\n").encode()
    files["manifest.json"] = (json.dumps(manifest(spec, base_dir), indent=1, sort_keys=True)
                              + "\n").encode()
    for rel, src in WORKFLOW_FILES.items():
        files[rel] = read(os.path.join(PKG, src))
    files["README.md"] = read(os.path.join(PKG, "workflow", "STUDY_README.md"))
    _sync(out, files)

    framework = git_state(PKG, untracked=True)
    lock = {"schema": 3, "mode": "pipeline", "hvr": "0.1", "spec_sha256": spec_sha256(spec),
            "environments": spec["environments"], "framework": framework, "sources": {},
            "files": lock_files(out)}
    _sync_file(os.path.join(out, "study.lock.json"),
               (json.dumps(lock, indent=2, sort_keys=True) + "\n").encode())
    history.append(out, {"event": "render", "mode": "pipeline",
                         "spec_sha256": lock["spec_sha256"], "spec": spec,
                         "steps": spec["order"],
                         "environments": spec["environments"],
                         "framework_sha": framework["repo_sha"],
                         "framework_dirty": framework["dirty"], "approved_by": approved_by})
    return lock
