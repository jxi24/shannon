# SPDX-License-Identifier: GPL-3.0-or-later
"""Runs one step of a pipeline study, inside that step's environment:

    python3 -m shannon.pipeline_step run --step NAME
    python3 -m shannon.pipeline_step finish        # summary, provenance, report (host)

Standard library only, so any image with python3 can run a step. The runner checks the
step's inputs and code against the hashes recorded when the study was rendered, runs the
script, checks that every declared output exists, and writes results/steps/NAME/step.json
with the hashes of what went in and what came out. step.json holds no times, so a
deterministic step reproduces it byte for byte.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(study: str) -> dict:
    with open(os.path.join(study, "config", "config.yaml")) as fh:
        return json.load(fh)


def dump(path: str, obj) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
    os.replace(tmp, path)


def run(study: str, name: str) -> int:
    cfg = load(study)
    s = cfg["steps"][name]
    for p in s["code"]:
        want = cfg["code"][p]["sha256"]
        if sha(os.path.join(study, p)) != want:
            raise SystemExit(f"step {name}: code file {p} changed since the study was rendered")
    for p in s["inputs"]:
        full = os.path.join(study, p)
        if not os.path.exists(full):
            raise SystemExit(f"step {name}: input {p} does not exist")
        if p in cfg["inputs"] and sha(full) != cfg["inputs"][p]["sha256"]:
            raise SystemExit(f"step {name}: input {p} changed since the study was rendered")
    out_dir = os.path.join(study, "results", "steps", name)
    os.makedirs(out_dir, exist_ok=True)
    script = s["run"]
    ext = os.path.splitext(script)[1]
    cmd = ([sys.executable, script] if ext == ".py" else ["sh", script] if ext == ".sh"
           else [os.path.join(".", script)]) + list(s["args"])
    step_cfg = os.path.join("config", "steps", f"{name}.json")
    with open(os.path.join(study, step_cfg)) as fh:
        given = json.load(fh)["parameters"]
    env = dict(os.environ, SHANNON_STEP=name, SHANNON_SEED=str(s["seed"]),
               SHANNON_PARAMS=step_cfg,
               SHANNON_OUT=os.path.join("results", "steps", name), PYTHONHASHSEED="0")
    print(f"[shannon] step {name}: {' '.join(cmd)}", flush=True)
    rc = subprocess.run(cmd, cwd=study, env=env).returncode
    if rc != 0:
        raise SystemExit(f"step {name}: {script} exited with {rc}")
    missing = [p for p in s["outputs"] if not os.path.isfile(os.path.join(study, p))]
    if missing:
        raise SystemExit(f"step {name}: declared output(s) not written: {missing}")
    extra = sorted(f for f in os.listdir(out_dir)
                   if f"results/steps/{name}/{f}" not in s["outputs"] and f != "step.json")
    if extra:
        raise SystemExit(f"step {name}: wrote undeclared file(s) {extra} in its output "
                         "directory; declare them under `outputs:`")
    check = None
    if s["kind"] == "check":
        try:
            with open(os.path.join(out_dir, "check.json")) as fh:
                got = json.load(fh)
            if not isinstance(got.get("passed"), bool) or "observed" not in got:
                raise ValueError('needs "passed": true|false and "observed"')
        except (OSError, ValueError) as err:
            raise SystemExit(f"step {name}: check.json is not a check result: {err}")
        check = {"expect": s["expect"], "passed": got["passed"], "observed": got["observed"]}
        print(f"[shannon] check {name}: {'PASSED' if got['passed'] else 'FAILED'} "
              f"(expected: {s['expect']}; observed: {got['observed']})", flush=True)
    dump(os.path.join(out_dir, "step.json"), {
        "step": name, "kind": s["kind"], "environment": cfg["environments"][s["environment"]],
        "command": [("python3" if ext == ".py" else cmd[0])] + cmd[1:], "seed": s["seed"],
        "deterministic": s["deterministic"], "scratch": sorted(s.get("scratch") or []),
        "config_sha256": sha(os.path.join(study, "config", "steps", f"{name}.json")),
        "parameters": given,
        **({"check": check} if check else {}),
        "code": {p: sha(os.path.join(study, p)) for p in s["code"]},
        "inputs": {p: sha(os.path.join(study, p)) for p in s["inputs"]},
        "outputs": {p: sha(os.path.join(study, p)) for p in s["outputs"]}})
    return 0


def finish(study: str, snakemake_version=None) -> int:
    cfg = load(study)
    res = os.path.join(study, "results")
    with open(os.path.join(study, "study.lock.json")) as fh:
        lock = json.load(fh)
    steps = {}
    for name in cfg["order"]:
        with open(os.path.join(res, "steps", name, "step.json")) as fh:
            steps[name] = json.load(fh)
    # One value per parameter, everywhere: each step must have run with the value the
    # manifest gives it.
    with open(os.path.join(study, "manifest.json")) as fh:
        manifest = json.load(fh)
    for name in cfg["order"]:
        want = {n: p["value"] for n, p in manifest["parameters"].items()
                if name in p["used_by"]}
        if steps[name].get("parameters") != want:
            raise SystemExit(f"step {name} ran with parameters {steps[name].get('parameters')} "
                             f"but the manifest gives it {want}: rerun it")
    dump(os.path.join(res, "summary.json"),
         {"mode": "pipeline", "study": cfg["study"], "purpose": cfg.get("purpose", "exploratory"),
          "manifest_sha256": sha(os.path.join(study, "manifest.json")),
          "parameters": {n: p["value"] for n, p in manifest["parameters"].items()},
          "order": cfg["order"], "steps": steps})
    changed = [r for r, d in lock["files"].items()
               if os.path.exists(os.path.join(study, r)) and sha(os.path.join(study, r)) != d]
    missing = [r for r in lock["files"] if not os.path.exists(os.path.join(study, r))]
    dump(os.path.join(res, "provenance.json"), {
        "mode": "pipeline", "study": cfg["study"], "spec_sha256": lock.get("spec_sha256"),
        "framework": lock.get("framework"), "sources": {},
        "environments": cfg["environments"],
        "inputs_match_lock": not changed and not missing,
        "inputs_changed": changed, "inputs_missing": missing,
        "versions": {"host python": sys.version.split()[0], "platform": platform.platform(),
                     "snakemake (host)": snakemake_version}})
    L = [f"# Study: {cfg['study']}", "", "## Question", "", cfg.get("question") or "(none)", "",
         "## Steps", "",
         "| step | kind | environment | script | outputs |", "|---|---|---|---|---|"]
    for name in cfg["order"]:
        s = cfg["steps"][name]
        env = cfg["environments"][s["environment"]] or "host (not pinned)"
        outs = "<br>".join(f"[{os.path.basename(p)}]({os.path.relpath(p, 'results')})"
                           for p in s["outputs"])
        L.append(f"| {name} | {s['kind']} | `{env}` | `{s['run']}` ({s['origin']}) | {outs} |")
    if manifest["parameters"]:
        L += ["", "## Parameters", "", "Declared once; every step received these values.", "",
              "| parameter | value | used by |", "|---|---|---|"]
        L += [f"| {n} | `{json.dumps(p['value'])}` | {', '.join(p['used_by'])} |"
              for n, p in manifest["parameters"].items()]
    for h in manifest.get("hardcoded_parameters", []):
        L += ["", f"> **{h['file']}** (step {h['step']}) contains the literal "
                  f"`{json.dumps(h['value'])}`, the value of parameter `{h['parameter']}`, "
                  "which that step is not given."]
    checks = [(n, steps[n]["check"]) for n in cfg["order"] if steps[n].get("check")]
    if checks:
        L += ["", "## Checks", "", "| check | expected (declared before the run) | observed | outcome |",
              "|---|---|---|---|"]
        L += [f"| {n} | {c['expect']} | {json.dumps(c['observed'])} | "
              f"{'passed' if c['passed'] else '**FAILED**'} |" for n, c in checks]
    else:
        L += ["", "## Checks", "", "No validation check was declared: nothing in this study "
              "may be described as verified."]
    if changed or missing:
        L += ["", f"> **Inputs were edited after rendering** ({', '.join(changed + missing)}); "
                  "these results are not what the spec describes."]
    L += ["", "## Provenance", "", f"- spec sha256: `{lock.get('spec_sha256')}`",
          f"- framework (shannon): `{(lock.get('framework') or {}).get('repo_sha')}`",
          f"- inputs match `study.lock.json`: **{'yes' if not changed and not missing else 'NO'}**",
          "", "## Reproduce", "", "From this directory, no AI involved:", "",
          "```bash", "snakemake --cores 4", "```", ""]
    with open(os.path.join(res, "report.md"), "w") as fh:
        fh.write("\n".join(L))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("what", choices=["run", "finish"])
    p.add_argument("--step")
    p.add_argument("--study", default=".")
    p.add_argument("--snakemake-version")
    a = p.parse_args(argv)
    study = os.path.abspath(a.study)
    return run(study, a.step) if a.what == "run" else finish(study, a.snakemake_version)


if __name__ == "__main__":
    sys.exit(main())
