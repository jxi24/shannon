# SPDX-License-Identifier: GPL-3.0-or-later
"""Write `record.json`: the manifest of the HEP Verifiable Record standard
(spec/hep-verifiable-record-0.2.md) for an exported bundle.

The manifest lists every file with its hash and origin, every step with what it read and
wrote, the environments, the pins, every attempt in the history, and the claims. It is
what a verifier that knows nothing about Shannon reads (tools/hvr_validate.py).

Origins in a plugin study: the spec and the manuscript are taken to be the agent's unless
the spec says otherwise, because the plugin spec format has no `author` field yet.
"""

from __future__ import annotations

import hashlib
import json
import os

import yaml

HVR = "0.2"
SKIP = ("record.json", "MANIFEST.sha256")


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _json(path):
    with open(path) as fh:
        return json.load(fh)


def _files(bundle):
    out = []
    for root, _d, names in os.walk(bundle):
        for n in names:
            rel = os.path.relpath(os.path.join(root, n), bundle).replace(os.sep, "/")
            if rel not in SKIP:
                out.append(rel)
    return sorted(out)


def _attempts(study):
    out = []
    path = os.path.join(study, "history.jsonl")
    if os.path.exists(path):
        with open(path) as fh:
            for line in fh:
                if line.strip():
                    h = json.loads(line)
                    out.append({"time": h.get("time"), "event": h.get("event"),
                                "spec_sha256": h.get("spec_sha256"),
                                **({"spec": h["spec"]} if h.get("spec") is not None else {}),
                                "status": h.get("status"),
                                "result_sha256": h.get("summary_sha256"),
                                "approved_by": h.get("approved_by")})
    return out


def _claims(study):
    path = os.path.join(study, "paper", "claims.yaml")
    with open(path) as fh:
        doc = yaml.safe_load(fh) or {}
    values = []
    for c in doc.get("claims") or []:
        for v in c.get("values") or []:
            art, _, pointer = str(v.get("source", "")).partition("#")
            values.append({"claim": c.get("id"), "printed": str(v.get("quoted")),
                           "artifact": "study/" + art, "pointer": pointer,
                           **({"tolerance": v["tolerance"]} if "tolerance" in v else {}),
                           **({"macro": v["macro"]} if v.get("macro") else {})})
    return {"manuscripts": ["study/" + doc["manuscript"]] if doc.get("manuscript") else [],
            "values": values,
            "figures": [{"id": f.get("id"), "artifact": "study/" + str(f.get("file"))}
                        for f in doc.get("figures") or []],
            "statements": [],
            "other_numbers": doc.get("other_numbers") or []}


def _pipeline(cfg, summary):
    """(steps, origin of each study-relative path)."""
    origin, steps = {}, []
    author = cfg.get("author", "agent")
    origin["spec.yaml"] = {"origin": author}
    for rel, c in cfg["code"].items():
        origin[rel] = {"origin": c["origin"]}
    for rel, i in cfg["inputs"].items():
        origin[rel] = {"origin": i["origin"], **({"source": i["source"]} if i["source"] else {})}
    for name in cfg["order"]:
        st = summary["steps"][name]
        s = cfg["steps"][name]
        outs = list(st["outputs"]) + [f"results/steps/{name}/step.json"]
        for rel in outs:
            origin[rel] = {"origin": "derived", "step": name}
        steps.append({"id": name, "kind": st["kind"], "environment": s["environment"],
                      "command": st["command"], "code": [f"study/{p}" for p in st["code"]],
                      "inputs": [f"study/{p}" for p in st["inputs"]],
                      "outputs": [f"study/{p}" for p in outs],
                      "parameters": {"seed": st["seed"]},
                      "deterministic": st["deterministic"],
                      "network": "none" if st.get("environment") else "host",
                      "status": "success"})
    fin = ["results/summary.json", "results/provenance.json", "results/report.md"]
    for rel in fin:
        origin[rel] = {"origin": "derived", "step": "finish"}
    steps.append({"id": "finish", "kind": "derive", "environment": "host",
                  "command": ["python3", "-m", "shannon.pipeline_step", "finish"],
                  "code": ["study/workflow/shannon/pipeline_step.py"],
                  "inputs": [f"study/results/steps/{n}/step.json" for n in cfg["order"]]
                  + ["study/study.lock.json"],
                  "outputs": [f"study/{p}" for p in fin], "parameters": {},
                  "deterministic": True, "network": "host", "status": "success"})
    envs = {n: {"image": img or "none", "sources": {}} for n, img in cfg["environments"].items()}
    envs["host"] = {"image": "none", "sources": {}}
    return steps, origin, envs


def _plugin(cfg, study):
    """Steps of a generator/analysis study, from its jobs."""
    origin, steps = {"spec.yaml": {"origin": "agent"}}, []
    code = sorted("study/" + os.path.relpath(os.path.join(r, f), study).replace(os.sep, "/")
                  for r, _d, fs in os.walk(os.path.join(study, "workflow")) for f in fs
                  if "__pycache__" not in r)
    res = os.path.join(study, "results")

    def have(rel):
        return os.path.isfile(os.path.join(study, rel))

    def step(sid, kind, env, ins, outs, params=None):
        outs = [o for o in outs if have(o)]
        for o in outs:
            origin[o] = {"origin": "derived", "step": sid}
        steps.append({"id": sid, "kind": kind, "environment": env,
                      "command": ["python3", "-m", "shannon.step", sid.split(":")[0]],
                      "code": code, "inputs": [f"study/{p}" for p in ins if have(p)],
                      "outputs": [f"study/{p}" for p in outs], "parameters": params or {},
                      "deterministic": True,
                      "network": "none" if cfg[env].get("image") else "host",
                      "status": "success"})

    def under(rel_dir):
        base = os.path.join(study, rel_dir)
        return sorted(os.path.relpath(os.path.join(r, f), study).replace(os.sep, "/")
                      for r, _d, fs in os.walk(base) for f in fs)

    preds = []
    for key, job in cfg["jobs"].items():
        meta = f"results/events/{key}.meta.json"
        pred = f"results/predictions/{key}.json"
        step(f"generate:{key}", "generate", "generator", under(job["inputs"]), [meta],
             {"seed": job["seed"], "events": cfg["events"]})
        step(f"predict:{key}", "select", "analysis", [meta], [pred])
        preds.append(pred)
    datas = []
    for setup in cfg["setups"]:
        d = f"results/data/{setup}.json"
        step(f"data:{setup}", "other", "analysis", [], [d])
        datas.append(d)
    step("compare", "compare", "analysis", preds + datas, ["results/summary.json"])
    step("image_info:generator", "other", "generator", [], ["results/images/generator.json"])
    step("image_info:analysis", "other", "analysis", [], ["results/images/analysis.json"])
    step("provenance", "derive", "analysis", ["study.lock.json"], ["results/provenance.json"])
    if have("results/inference.json"):
        step("infer", "fit", "analysis", ["results/summary.json"] + preds + datas,
             ["results/inference.json"])
    step("report", "plot", "analysis", ["results/summary.json", "results/provenance.json"],
         ["results/report.md"] + under("results/plots"))
    for rel in under("results"):          # anything else a step wrote
        origin.setdefault(rel, {"origin": "derived", "step": "report"})
    envs = {r: {"image": cfg[r].get("image") or "none",
                "sources": cfg[r].get("sources") or {}} for r in ("generator", "analysis")}
    del res
    return steps, origin, envs


def build(bundle: str, *, title: str, creators: list) -> dict:
    study = os.path.join(bundle, "study")
    with open(os.path.join(study, "config", "config.yaml")) as fh:
        cfg = yaml.safe_load(fh)
    lock = _json(os.path.join(study, "study.lock.json"))
    summary = _json(os.path.join(study, "results", "summary.json"))
    pipeline = cfg.get("mode") == "pipeline"
    steps, origin, envs = _pipeline(cfg, summary) if pipeline else _plugin(cfg, study)
    author = cfg.get("author", "agent")
    artifacts = []
    for rel in _files(bundle):
        inner = rel[len("study/"):] if rel.startswith("study/") else None
        if inner in origin:
            o = origin[inner]
        elif inner and inner.startswith("paper/"):
            o = {"origin": "derived", "step": "tex"} if inner.endswith("shannon-numbers.tex") \
                else {"origin": author}
        else:   # rendered inputs, config, workflow code, lock, history, bundle metadata
            o = {"origin": "tool"}
        artifacts.append({"path": rel, "sha256": _sha(os.path.join(bundle, rel)), **o})
    if pipeline:   # scratch outputs: hashed by their step, used downstream, not deposited
        for name, st in summary["steps"].items():
            for rel in st.get("scratch") or []:
                if not os.path.exists(os.path.join(study, rel)):
                    artifacts.append({"path": f"study/{rel}", "sha256": st["outputs"][rel],
                                      "origin": "derived", "step": name, "retained": False})
        artifacts.sort(key=lambda a: a["path"])
    if any(a.get("step") == "tex" for a in artifacts):
        steps.append({"id": "tex", "kind": "derive", "environment": "host",
                      "command": ["python3", "-m", "shannon", "tex"], "code": [],
                      "inputs": ["study/results/summary.json"],
                      "outputs": ["study/paper/shannon-numbers.tex"], "parameters": {},
                      "deterministic": True, "network": "host", "status": "success"})
        envs.setdefault("host", {"image": "none", "sources": {}})
    attempts = _attempts(study)
    from . import changes as changes_mod
    hist = []
    hpath = os.path.join(study, "history.jsonl")
    if os.path.exists(hpath):
        with open(hpath) as fh:
            hist = [json.loads(line) for line in fh if line.strip()]
    checks = [{"id": n, "step": n, **st["check"]}
              for n, st in (summary.get("steps") or {}).items() if st.get("check")] \
        if pipeline else []
    approved = next((a["approved_by"] for a in reversed(attempts)
                     if a["event"] == "render"), None)
    fw = lock.get("framework") or {}
    pinned = all("@sha256:" in str(e["image"]) for n, e in envs.items() if n != "host") \
        and not fw.get("dirty") and fw.get("dirty") is not None
    return {"hvr": HVR, "title": title, "creators": creators,
            "purpose": cfg.get("purpose") or "exploratory",
            "checks": checks,
            "changes_after_results": changes_mod.after_results(hist),
            "responsibility": [], "reproductions": [],
            **({"manifest": {"path": "study/manifest.json",
                             "sha256": _sha(os.path.join(study, "manifest.json"))},
                "parameters": summary.get("parameters", {})}
               if os.path.exists(os.path.join(study, "manifest.json")) else {}),
            "producer": {"software": "shannon", "mode": "pipeline" if pipeline else "plugin"},
            "intent": {"question": cfg.get("question", ""), "spec": "study/spec.yaml",
                       "spec_sha256": lock.get("spec_sha256"), "approved_by": approved},
            "artifacts": artifacts, "steps": steps, "environments": envs,
            "pins": {"framework": fw, "sources": lock.get("sources") or {}},
            "attempts": attempts,
            "result": {"artifact": "study/results/summary.json",
                       "sha256": _sha(os.path.join(study, "results", "summary.json"))},
            "claims": _claims(study), "level": 2 if pinned else 1}


def write(bundle: str, *, title: str, creators: list) -> dict:
    rec = build(bundle, title=title, creators=creators)
    with open(os.path.join(bundle, "record.json"), "w") as fh:
        json.dump(rec, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return rec
