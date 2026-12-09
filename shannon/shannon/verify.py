# SPDX-License-Identifier: GPL-3.0-or-later
"""Independently check a shannon bundle. For referees.

    python3 -m shannon verify <bundle>            # integrity, derivation, provenance, claims
    python3 -m shannon verify <bundle> --rerun    # also rerun everything and compare

Run it with a shannon you trust (a release, or a checkout you reviewed): the inputs are
re-derived with *your* framework and the bundle's own code is only compared against it.

 1 integrity    every file matches MANIFEST.sha256; nothing unlisted
 2 sources      each pinned source fetched online by commit (or --source name=path)
                and checked against its commit hash
 3 derivation   re-rendering study/spec.yaml with your shannon and those sources gives
                the bundle's tool inputs, config and workflow code byte for byte -- so
                no input, setting or workflow step was changed after the spec
 4 provenance   results came from inputs matching the lock, in an image holding the
                pinned source commits, and summary.json is a logged run's output
 5 history      every spec rendered and every run, so dropped variants are visible
 6 physics      caveats the results rest on: notes (conversion fallbacks, covariance
                choices), empty samples, low statistics, synthetic tool
 7 claims       every number and figure in paper/claims.yaml against the results
 8 rerun        (--rerun) the whole workflow again, in the pinned image without network;
                identical or statistically compatible, and the claims hold again
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

import yaml

PASS, WARN, FAIL, INFO = "PASS", "WARN", "FAIL", "INFO"


class Report:
    def __init__(self):
        self.rows = []

    def add(self, check, status, detail):
        self.rows.append((check, status, detail))
        print(f"[{status}] {check}: {detail}", flush=True)

    @property
    def failed(self):
        return any(s == FAIL for _c, s, _d in self.rows)

    def markdown(self, bundle):
        icon = {PASS: "✅", WARN: "⚠️", FAIL: "❌", INFO: "ℹ️"}
        L = [f"# Verification of `{os.path.basename(os.path.abspath(bundle))}`", "",
             f"**Overall: {'FAIL' if self.failed else 'PASS'}**", "",
             "| | check | detail |", "|---|---|---|"]
        return "\n".join(L + [f"| {icon[s]} | {c} | {d.replace('|', '/')} |"
                              for c, s, d in self.rows]) + "\n"


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _json(path):
    with open(path) as fh:
        return json.load(fh)


def check_integrity(bundle, rep):
    listed = {}
    with open(os.path.join(bundle, "MANIFEST.sha256")) as fh:
        for line in fh:
            if line.strip():
                d, rel = line.rstrip("\n").split("  ", 1)
                listed[rel] = d
    bad = [r for r, d in listed.items() if not os.path.isfile(os.path.join(bundle, r))
           or _sha(os.path.join(bundle, r)) != d]
    present = {os.path.relpath(os.path.join(r, n), bundle)
               for r, _d, ns in os.walk(bundle) for n in ns}
    extra = sorted(present - set(listed) - {"MANIFEST.sha256"})
    if bad or extra:
        rep.add("integrity", FAIL, f"{len(bad)} changed/missing {bad[:5]}; "
                f"{len(extra)} unlisted {extra[:5]}")
    else:
        rep.add("integrity", PASS, f"{len(listed)} files match MANIFEST.sha256")


def fetch_sources(pins, tmp, overrides, rep):
    """Every source either role pins, fetched by commit and hash-checked."""
    dirs = {}
    for role, srcs in (pins.get("sources") or {}).items():
        for name, src in (srcs or {}).items():
            if name in overrides:
                path = overrides[name]
            else:
                path = os.path.join(tmp, "sources", name)
                r = subprocess.run(["git", "clone", "--quiet", "--filter=blob:none",
                                    "--no-checkout", src["repo"], path],
                                   capture_output=True, text=True)
                if r.returncode == 0:
                    r = subprocess.run(["git", "-C", path, "checkout", "--quiet",
                                        src["commit"]], capture_output=True, text=True)
                if r.returncode != 0:
                    rep.add("sources", FAIL, f"could not fetch {role} source {name} "
                            f"{src['repo']} @ {src['commit'][:12]}: {r.stderr.strip()[-200:]}"
                            f" (or pass --source {name}=<checkout>)")
                    continue
            head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"],
                                  capture_output=True, text=True).stdout.strip()
            if head != src["commit"]:
                rep.add("sources", FAIL, f"{role} source {name}: checkout is at {head[:12]}, "
                        f"pin is {src['commit'][:12]}")
                continue
            rep.add("sources", PASS if not src.get("dirty") else WARN,
                    f"{role} source {name} {src['repo']} @ {src['commit'][:12]} (hash checked)"
                    + ("; rendered from a checkout with uncommitted changes"
                       if src.get("dirty") else ""))
            dirs[name] = path
    return dirs


def check_citations(study, rep, paper=None):
    """Every cited reference must exist in INSPIRE-HEP or on arXiv and be the paper the
    bibliography says it is (HVR control P18)."""
    from . import cite
    pdir = os.path.join(study, "paper")
    bibs = sorted(f for f in os.listdir(pdir) if f.endswith(".bib")) if os.path.isdir(pdir) \
        else []
    if not bibs:
        rep.add("citations", WARN, "no .bib file in the record: the references were not checked")
        return
    with open(os.path.join(pdir, bibs[0]), encoding="utf-8", errors="replace") as fh:
        bib = fh.read()
    tex = paper if paper and paper.endswith(".tex") else next(
        (os.path.join(pdir, f) for f in sorted(os.listdir(pdir))
         if f.endswith(".tex") and f != "shannon-numbers.tex"), None)
    tex_text = None
    if tex:
        with open(tex, encoding="utf-8", errors="replace") as fh:
            tex_text = fh.read()
    res = cite.check(bib, tex_text)
    for r in res["entries"]:
        if r["status"] in ("NOT FOUND", "MISMATCH", "MISSING"):
            rep.add("citations", FAIL, f"{r['key']}: {r['status']}: {r['detail']}")
    if res["errors"]:
        rep.add("citations", WARN, f"{len(res['errors'])} reference(s) could not be looked up "
                f"(no network access to INSPIRE or arXiv?): {res['errors'][:5]}")
    if res["unchecked"]:
        rep.add("citations", INFO, f"{len(res['unchecked'])} reference(s) have no arXiv "
                f"number, DOI or INSPIRE key and need a person: {res['unchecked'][:8]}")
    if not res["bad"] and not res["errors"]:
        rep.add("citations", PASS, f"{res['checked']} cited reference(s) exist in INSPIRE or "
                "on arXiv with matching title, first author and year")


def check_record(bundle, rep):
    """record.json (the HEP Verifiable Record manifest) must describe exactly these files."""
    path = os.path.join(bundle, "record.json")
    if not os.path.exists(path):
        rep.add("record", INFO, "no record.json: this bundle predates the HEP Verifiable "
                "Record manifest")
        return
    try:
        rec = _json(path)
        listed = {a["path"]: a["sha256"] for a in rec["artifacts"]}
    except (ValueError, KeyError, TypeError) as err:
        rep.add("record", FAIL, f"record.json cannot be read: {err}")
        return
    kept = {a["path"] for a in rec["artifacts"] if a.get("retained", True)}
    bad = sorted(p for p, d in listed.items() if p in kept
                 and (not os.path.isfile(os.path.join(bundle, p))
                      or _sha(os.path.join(bundle, p)) != d))
    present = {os.path.relpath(os.path.join(r, f), bundle).replace(os.sep, "/")
               for r, _d, fs in os.walk(bundle) for f in fs}
    unlisted = sorted(present - set(listed) - {"record.json", "MANIFEST.sha256"})
    if "changes_after_results" in rec:
        from . import changes as changes_mod
        mine = changes_mod.after_results(_history(os.path.join(bundle, "study")))
        if json.dumps(mine, sort_keys=True) != json.dumps(rec["changes_after_results"],
                                                          sort_keys=True):
            rep.add("record", FAIL, f"record.json lists {len(rec['changes_after_results'])} "
                    f"change(s) after results; the history shows {len(mine)}")
    if bad or unlisted:
        rep.add("record", FAIL, f"record.json does not describe this bundle: "
                f"{len(bad)} file(s) differ {bad[:3]}, {len(unlisted)} unlisted {unlisted[:3]}")
    else:
        derived = sum(a.get("origin") == "derived" for a in rec["artifacts"])
        rep.add("record", PASS, f"record.json (HVR {rec.get('hvr')}) lists all {len(listed)} "
                f"files: {derived} derived by {len(rec.get('steps', []))} steps, "
                f"{sum(a.get('origin') == 'agent' for a in rec['artifacts'])} written by an "
                f"agent, {sum(a.get('origin') == 'human' for a in rec['artifacts'])} by a person")


def check_derivation(bundle, source_dirs, tmp, rep):
    from . import render as render_mod
    study = os.path.join(bundle, "study")
    with open(os.path.join(study, "spec.yaml")) as fh:
        spec_text = fh.read()
    out = os.path.join(tmp, "rerender")
    try:
        mine = render_mod.render(spec_text, out, source_dirs=source_dirs, base_dir=study)
    except Exception as err:  # noqa: BLE001 -- any failure is a finding
        rep.add("derivation", FAIL, f"re-render failed: {err}")
        return
    theirs = _json(os.path.join(study, "study.lock.json"))
    fw_mine, fw_theirs = mine["framework"], theirs["framework"]
    rep.add("framework", INFO, f"study rendered with shannon {fw_theirs.get('repo_sha', '?')[:12]}"
            f"{' (uncommitted)' if fw_theirs.get('dirty') else ''}; re-derived with yours, "
            f"{fw_mine.get('repo_sha', '?')[:12]}{' (uncommitted)' if fw_mine.get('dirty') else ''}")
    if mine["spec_sha256"] != theirs["spec_sha256"]:
        rep.add("derivation", FAIL, "spec hash differs from study.lock.json")
        return
    a, b = mine["files"], theirs["files"]
    differ = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    on_disk = sorted(k for k, d in b.items() if not os.path.exists(os.path.join(study, k))
                     or _sha(os.path.join(study, k)) != d)
    if differ or on_disk:
        rep.add("derivation", FAIL, f"not derived from spec + sources + framework: "
                f"{(differ + on_disk)[:6]}")
    else:
        rep.add("derivation", PASS, f"all {len(a)} inputs (tool inputs, config, workflow and "
                "plugin code) re-derive byte for byte")


def _history(study):
    p = os.path.join(study, "history.jsonl")
    if not os.path.exists(p):
        return []
    with open(p) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def check_provenance(bundle, rep):
    study = os.path.join(bundle, "study")
    prov = _json(os.path.join(study, "results", "provenance.json"))
    rep.add("provenance", PASS if prov.get("inputs_match_lock") else FAIL,
            "results made from inputs matching the lock" if prov.get("inputs_match_lock")
            else f"inputs changed before the results: {prov.get('inputs_changed')}")
    m = prov.get("image_matches_sources")
    if m is True:
        rep.add("provenance", PASS, "each image holds the source commits its role pins "
                f"(generator {prov['generator']['image']}, analysis {prov['analysis']['image']})")
    elif m is False:
        rep.add("provenance", FAIL, "image does not hold the pinned sources: "
                + "; ".join(prov.get("image_source_mismatch", [])))
    elif prov.get("sources"):
        rep.add("provenance", WARN, "; ".join(prov.get("image_source_mismatch", []))
                or "image source commits unknown")
    summ = _sha(os.path.join(study, "results", "summary.json"))
    if any(h.get("event") == "run" and h.get("status") == "success"
           and h.get("summary_sha256") == summ for h in _history(study)):
        rep.add("provenance", PASS, "summary.json is the output of a logged successful run")
    else:
        rep.add("provenance", FAIL, "no logged successful run produced this summary.json")


def check_recompute(bundle, rep):
    """Recompute summary.json from the bundle's own predictions and data with the
    referee's shannon. Hashes and history can be re-forged together with an edited
    summary; the statistics cannot, short of forging the predictions too (which a
    rerun catches)."""
    from . import analysis
    study = os.path.join(bundle, "study")
    try:
        with open(os.path.join(study, "config", "config.yaml")) as fh:
            cfg = yaml.safe_load(fh)
        if cfg.get("mode") == "pipeline":
            return _check_step_outputs(study, rep)
        new = dict(_numbers(analysis.compare(cfg, os.path.join(study, "results"))))
    except Exception as err:  # a bundle the referee's shannon cannot read
        rep.add("recompute", FAIL, f"could not recompute summary.json: {err}")
        return
    old = dict(_numbers(_json(os.path.join(study, "results", "summary.json"))))
    bad = [k for k in sorted(set(old) | set(new))
           if not (k in old and k in new and _close(old[k], new[k]))]
    if bad:
        rep.add("recompute", FAIL, f"summary.json does not follow from the bundle's own "
                f"predictions and data: {len(bad)} number(s) differ, e.g. " + "; ".join(
                    f"{k}: {old.get(k)} vs recomputed {new.get(k)}" for k in bad[:3]))
    else:
        rep.add("recompute", PASS, f"summary.json recomputed from the bundle's predictions "
                f"and data: all {len(old)} numbers agree")


def _check_parameters(study, summary, rep):
    """One value per parameter across all steps, and the manifest is the one the run used."""
    path = os.path.join(study, "manifest.json")
    if not os.path.isfile(path):
        rep.add("parameters", INFO, "no manifest.json: this record predates the manifest")
        return
    man = _json(path)
    problems = []
    if summary.get("manifest_sha256") != _sha(path):
        problems.append("the run was made with a different manifest than the one deposited")
    for st_name, st in summary.get("steps", {}).items():
        want = {n: p["value"] for n, p in man["parameters"].items() if st_name in p["used_by"]}
        if st.get("parameters") != want:
            problems.append(f"step {st_name} ran with {st.get('parameters')} but the manifest "
                            f"gives it {want}")
    seen = {}
    for st_name, st in summary.get("steps", {}).items():
        for n, v in (st.get("parameters") or {}).items():
            seen.setdefault(n, {}).setdefault(json.dumps(v, sort_keys=True), []).append(st_name)
    for n, values in seen.items():
        if len(values) > 1:
            problems.append(f"parameter {n} has different values in different steps: "
                            + "; ".join(f"{v} in {', '.join(s)}" for v, s in values.items()))
    if problems:
        rep.add("parameters", FAIL, "; ".join(problems[:4]))
    else:
        shared = sum(len(p["used_by"]) > 1 for p in man["parameters"].values())
        rep.add("parameters", PASS, f"{len(man['parameters'])} parameter(s) declared once in "
                f"manifest.json; {shared} shared between steps, each with one value everywhere")
    for h in man.get("hardcoded_parameters", []):
        rep.add("parameters", WARN, f"{h['file']} (step {h['step']}) contains the literal "
                f"{json.dumps(h['value'])}, the value of parameter `{h['parameter']}`, which "
                "that step is not given: it would keep the old value if the parameter changed")


def _check_step_outputs(study, rep):
    """Pipeline studies: every file a step recorded (code, inputs, outputs) must still
    have the hash the run recorded. Re-executing the steps is what --rerun does."""
    summary = _json(os.path.join(study, "results", "summary.json"))
    bad, n = [], 0
    scratch = {p for st in summary.get("steps", {}).values() for p in st.get("scratch") or []}
    for name, st in summary.get("steps", {}).items():
        for group in ("code", "inputs", "outputs"):
            for rel, digest in (st.get(group) or {}).items():
                n += 1
                path = os.path.join(study, rel)
                if not os.path.isfile(path):
                    if rel not in scratch:
                        bad.append(f"{rel} ({name}) is missing")
                elif _sha(path) != digest:
                    bad.append(f"{rel} ({name}) is not the file the run recorded")
        cfg_file = os.path.join(study, "config", "steps", f"{name}.json")
        if not os.path.isfile(cfg_file) or _sha(cfg_file) != st.get("config_sha256"):
            bad.append(f"step {name} was not run with the configuration in this record "
                       "(its arguments, seed or environment differ from the specification)")
        step_json = os.path.join(study, "results", "steps", name, "step.json")
        if not os.path.isfile(step_json) or _json(step_json) != st:
            bad.append(f"results/steps/{name}/step.json disagrees with summary.json")
    _check_parameters(study, summary, rep)
    if bad:
        rep.add("recompute", FAIL, f"step records and files disagree: {'; '.join(bad[:4])}")
    else:
        rep.add("recompute", PASS, f"all {n} files the steps read and wrote match the hashes "
                "the run recorded (steps are re-executed only with --rerun)")


def _close(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b or abs(a - b) <= 1e-9 * max(abs(a), abs(b), 1e-300)
    return a == b


def check_history(bundle, rep):
    study = os.path.join(bundle, "study")
    hist = _history(study)
    if not hist:
        rep.add("history", WARN, "no history.jsonl: what was tried before is unknown")
        return
    renders = [h for h in hist if h.get("event") == "render"]
    runs = [h for h in hist if h.get("event") == "run"]
    final = _json(os.path.join(study, "study.lock.json"))["spec_sha256"]
    seen, earlier = set(), []
    for h in renders:
        if h["spec_sha256"] not in seen:
            seen.add(h["spec_sha256"])
            if h["spec_sha256"] != final:
                earlier.append(h)
    approved = sorted({h["approved_by"] for h in renders if h.get("approved_by")})
    rep.add("history", INFO, f"{len(renders)} render(s) of {len(seen)} spec(s); "
            f"{sum(r.get('status') == 'success' for r in runs)} successful, "
            f"{sum(r.get('status') == 'error' for r in runs)} failed run(s); plan approved by: "
            f"{', '.join(approved) or 'not recorded'}")
    from . import changes as changes_mod
    after = changes_mod.after_results(hist)
    for c in after:
        rep.add("history", WARN, f"CHANGED AFTER RESULTS EXISTED (spec {str(c['from_spec'])[:12]} "
                f"had a {c['results_existed']} run, then spec {str(c['to_spec'])[:12]}): "
                + changes_mod.describe(c))
    if not after and len(seen) == 1:
        rep.add("history", PASS, "one specification, rendered before any result existed: "
                "nothing was adjusted after seeing a result")
    detailed = {c["from_spec"] for c in after if c["detail"]}
    for h in earlier:
        if h["spec_sha256"] in detailed:
            continue
        scan = (h.get("scan") or {}).get("parameters")
        inf = h.get("inference") or {}
        what = f"variants {h.get('variants')}, setups {h.get('setups')}"
        if scan:
            what += f", scan {json.dumps(scan, sort_keys=True)}"
        if inf:
            what += f", inference {inf.get('type')}/{inf.get('method')} on {inf.get('measurements')}"
        rep.add("history", WARN, f"earlier spec {h['spec_sha256'][:12]} ({what}) was rendered "
                "and is not the one reported")


def check_physics(bundle, rep):
    study = os.path.join(bundle, "study")
    s = _json(os.path.join(study, "results", "summary.json"))
    if s.get("mode") == "pipeline":
        checks = {n: st["check"] for n, st in s["steps"].items() if st.get("check")}
        for n, c in checks.items():
            rep.add("checks", PASS if c["passed"] else FAIL,
                    f"{n}: expected {c['expect']}; observed {json.dumps(c['observed'])}"
                    + ("" if c["passed"] else " -- a result whose check failed must not be "
                       "claimed"))
        if not checks:
            rep.add("checks", WARN, "no validation check was declared (known limit, closure "
                    "test, independent method, benchmark): nothing here may be described as "
                    "verified")
        host = sorted(n for n, st in s["steps"].items() if not st.get("environment"))
        if host:
            rep.add("physics", WARN, f"step(s) {host} ran on the producer's host, not in a "
                    "pinned image: they cannot be reproduced exactly")
        loose = sorted(n for n, st in s["steps"].items() if not st.get("deterministic"))
        if loose:
            rep.add("physics", INFO, f"step(s) {loose} are declared non-deterministic")
        return
    rep.add("checks", WARN, "plugin studies cannot declare validation checks yet: nothing "
            "here may be described as verified")
    if str(s.get("generator", "")).startswith("synthetic"):
        rep.add("physics", WARN, "synthetic plugin: results test the workflow, not physics")
    notes = {}
    for r in s["measurements"]:
        for v in r["variants"].values():
            if v.get("note"):
                notes.setdefault(v["note"], set()).add(r["measurement"])
    data_notes = {}
    for f in os.listdir(os.path.join(study, "results", "data")):
        for name, m in _json(os.path.join(study, "results", "data", f))["measurements"].items():
            if m.get("note"):
                data_notes.setdefault(m["note"], set()).add(name)
    for text, ms in {**notes, **data_notes}.items():
        rep.add("physics", WARN, f"{text} -- {len(ms)} measurement(s): {sorted(ms)[:4]}")
    for e in s.get("empty", []):
        rep.add("physics", WARN if e.get("reason") else FAIL,
                f"{e['measurement']} ({e['variant']}) selected no events"
                + (f" (expected: {e['reason']})" if e.get("reason") else ""))
    inf_path = os.path.join(study, "results", "inference.json")
    if os.path.exists(inf_path):
        inf = _json(inf_path)
        for w in inf.get("warnings", []):
            rep.add("inference", WARN, w)
        if not inf.get("warnings"):
            rep.add("inference", PASS, f"{inf.get('type')} by {inf.get('method')}: no warnings")
        for n in inf.get("notes", []):
            rep.add("inference", INFO, n)
    sel = {r["measurement"]: min((v.get("selected_events") or 0) for v in r["variants"].values())
           for r in s["measurements"] if r["variants"]}
    low = {k: v for k, v in sel.items() if 0 < v < 1000}
    if low:
        rep.add("physics", WARN, f"few selected events (MC-statistics limited): {low}")


def check_claims(root, rep, label="claims"):
    from . import claims as claims_mod
    path = os.path.join(root, "paper", "claims.yaml")
    if not os.path.exists(path):
        rep.add(label, FAIL, "paper/claims.yaml missing")
        return
    res = claims_mod.check(path, root)
    for c in res["claims"]:
        vals = "; ".join(f"{v.get('quoted')} vs {v.get('actual', v.get('error'))}"
                         for v in c["values"])
        rep.add(label, PASS if c["ok"] else FAIL, f"{c['id']} ({c['where']}): {vals}"
                + ("" if c["ok"] else f" -- {c.get('error', 'not supported by the results')}"))
    for f in res["figures"]:
        rep.add(label, PASS if f["ok"] else FAIL, f"{f['id']} ({f['where']}): {f['file']}"
                + ("" if f["ok"] else f" -- {f['error']}"))


def check_paper(root, rep, paper=None, label="paper"):
    """The manuscript against the claims: the referee's copy (--paper) and/or the one the
    bundle carries. Without either, say so: the claims file alone proves nothing about
    what the paper prints."""
    from . import claims as claims_mod
    path = os.path.join(root, "paper", "claims.yaml")
    if not os.path.exists(path):
        return
    from . import tex
    problem = tex.numbers_file_problem(root)
    if problem:
        rep.add(label, FAIL, f"paper/{tex.NUMBERS} is not what the results generate, so the "
                f"typeset paper shows other values than the workflow's: {problem}")
    elif os.path.exists(os.path.join(root, "paper", tex.NUMBERS)):
        rep.add(label, PASS, f"paper/{tex.NUMBERS} is exactly what the results generate")
    try:
        bundled = claims_mod.manuscript_of(path, root)
    except claims_mod.ClaimError as err:
        rep.add(label, FAIL, f"manuscript named in claims.yaml: {err}")
        return
    if bundled and not os.path.isfile(bundled):
        rep.add(label, FAIL, "claims.yaml names a manuscript that is not in the bundle")
        bundled = None
    todo = [(p, w) for p, w in ((paper, "the manuscript you gave (--paper)"),
                                (bundled, "the manuscript in the bundle")) if p]
    if not todo:
        rep.add(label, WARN, "the manuscript was NOT checked against the claims: the bundle "
                "carries none and no --paper was given, so a number printed in the paper "
                "but absent from the claims would go unnoticed")
        return
    if bundled and not paper:
        rep.add(label, WARN, "checked the manuscript in the bundle; pass --paper with the "
                "submitted manuscript to be sure it is the same text")
    r = {}
    for p, what in todo:
        try:
            r = claims_mod.check_paper(p, path, root)
        except (claims_mod.ClaimError, OSError, subprocess.CalledProcessError) as err:
            rep.add(label, FAIL, f"{what} could not be read: {err}")
            continue
        if r["unsupported"]:
            rep.add(label, FAIL, f"{what} prints {len(r['unsupported'])} number(s) that are "
                    "neither a claim tied to a workflow output, an input in the spec, nor "
                    "declared in other_numbers: " + ", ".join(r["unsupported"][:12])
                    + (" ..." if len(r["unsupported"]) > 12 else ""))
        if r["claims_absent"]:
            rep.add(label, FAIL, f"{len(r['claims_absent'])} claimed value(s) do not appear in "
                    f"{what} (the claims describe a different text): "
                    + ", ".join(r["claims_absent"][:12])
                    + (" ..." if len(r["claims_absent"]) > 12 else ""))
        if r["other_without_reason"]:
            rep.add(label, FAIL, "other_numbers without a reason: "
                    + ", ".join(r["other_without_reason"]))
        words = r.get("verified_words") or []
        if words:
            try:
                summ = _json(os.path.join(root, "results", "summary.json"))
                passed = sum(bool((st.get("check") or {}).get("passed"))
                             for st in (summ.get("steps") or {}).values())
            except (OSError, ValueError):
                passed = 0
            shown = ", ".join(sorted(set(words)))
            if not passed:
                rep.add(label, FAIL, f"{what} says {shown} ({len(words)} time(s)) but the "
                        "record holds no executed check that passed: an unsupported claim "
                        "of verification")
                r["ok"] = False
            else:
                rep.add(label, INFO, f"{what} says {shown} ({len(words)} time(s)); the record "
                        f"holds {passed} passing check(s): confirm each statement rests on one")
        if r["ok"]:
            rep.add(label, PASS, f"{what}: all {r['n_numbers']} decimal numbers are claims, "
                    "spec inputs or declared other_numbers; every claim appears in it")
    if r.get("other_numbers"):
        rep.add(label, INFO, "numbers the authors declare as not from the workflow: "
                + "; ".join(f"{o.get('value')} ({o.get('why')})" for o in r["other_numbers"]
                            if isinstance(o, dict)))


LEVELS = {0: "no guarantee", 1: "numbers", 2: "reproducible", 3: "re-executed",
          4: "attested"}
PURPOSE_NEEDS = {"exploratory": (0, 0, False), "publication": (2, 1, True),
                 "decision": (3, 2, True)}     # (level, passing checks, approval)


def level(rep, pins, cfg, reran):
    """The adoption level this bundle reaches, and what the next one needs.

    1 numbers       every number and figure in the manuscript comes from a workflow output
                    (claims hold and a manuscript was checked against them)
    2 reproducible  level 1, every verify check passes, and everything is pinned so that
                    anyone can rerun it: committed framework and sources, images by digest
    3 attested      level 2, and the run was signed by a runner the authors do not control
                    (reserved: not implemented in this version)
    """
    failed = {c for c, s, _d in rep.rows if s == FAIL}
    paper_ok = any(c == "paper" and s == PASS and "manuscript" in d for c, s, d in rep.rows)
    missing = []
    if failed & {"integrity", "record"}:
        missing.append("an intact record")
    if failed & {"claims", "claims (rerun)"}:
        missing.append("claims that hold")
    if "paper" in failed:
        missing.append("a manuscript that agrees with the claims")
    elif not paper_ok:
        missing.append("a manuscript to check (in the bundle, or --paper)")
    if missing:
        return 0, "level 1 needs " + " and ".join(missing)
    need = []
    if failed:
        need.append("every check to pass (failing: " + ", ".join(sorted(failed)) + ")")
    states = {"framework": pins.get("framework") or {}}
    for role, srcs in (pins.get("sources") or {}).items():
        for name, st in (srcs or {}).items():
            states[f"{role} source {name}"] = st or {}
    loose = [n for n, st in states.items()
             if st.get("dirty") or st.get("dirty") is None
             or (st.get("repo_sha") or st.get("commit") or "unknown") == "unknown"]
    if loose:
        need.append("committed code (not citable by commit: " + ", ".join(loose) + ")")
    if cfg.get("mode") == "pipeline":
        unpinned = [n for n, img in (cfg.get("environments") or {}).items()
                    if "@sha256:" not in str(img or "")]
    else:
        unpinned = [r for r in ("generator", "analysis")
                    if "@sha256:" not in str((cfg.get(r) or {}).get("image") or "")]
    if unpinned:
        need.append("images pinned by digest (" + ", ".join(unpinned) + ")")
    if need:
        return 1, "level 2 needs " + "; ".join(need)
    if reran and not failed & {"rerun", "claims (rerun)"} \
            and any(c == "rerun" and st == PASS for c, st, _d in rep.rows):
        return 3, "re-executed here in the pinned environments; level 4 (a run signed by " \
                  "an independent runner) is not implemented yet"
    extra = "; reproduced by your rerun" if reran and "rerun" not in failed else \
        "; not rerun here (add --rerun to regenerate the events)"
    return 2, "level 3 needs a re-execution" + extra


def check_purpose(bundle, cfg, lvl, rep):
    """What the result is offered for decides the evidence required (HVR section 6)."""
    purpose = cfg.get("purpose") or "exploratory"
    need_level, need_checks, need_approval = PURPOSE_NEEDS.get(purpose, (9, 9, True))
    study = os.path.join(bundle, "study")
    passed = failed = 0
    try:
        for st in (_json(os.path.join(study, "results", "summary.json")).get("steps")
                   or {}).values():
            if st.get("check"):
                passed += bool(st["check"]["passed"])
                failed += not st["check"]["passed"]
    except (OSError, ValueError):
        pass
    approved = any(h.get("event") == "render" and h.get("approved_by")
                   for h in _history(study))
    unmet = []
    if lvl < need_level:
        unmet.append(f"level {need_level} (reached {lvl})")
    if passed < need_checks:
        unmet.append(f"{need_checks} passing check(s) (have {passed})")
    if failed and purpose != "exploratory":
        unmet.append(f"no failed checks (have {failed})")
    if need_approval and not approved:
        unmet.append("approval by a named person")
    if purpose == "decision":
        unmet.append("an independent reproduction by a different route, an assumptions "
                     "list and signatures (not supported by this implementation yet)")
    if purpose == "exploratory":
        rep.add("purpose", INFO, "exploratory: this record supports exploration only. It is "
                "not evidence for a publication or a decision, whatever the checks above say")
    elif unmet:
        rep.add("purpose", FAIL, f"offered for {purpose.upper()} but lacks: " + "; ".join(unmet))
    else:
        rep.add("purpose", PASS, f"meets what this implementation can check for {purpose}")


def _numbers(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _numbers(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _numbers(v, f"{path}[{i}]")
    elif isinstance(node, (int, float)) and not isinstance(node, bool):
        yield path, node


def rerun(bundle, tmp, cores, rep):
    import yaml
    study = os.path.join(bundle, "study")
    work = os.path.join(tmp, "rerun")
    skip = {"results", "logs", "history.jsonl"}
    shutil.copytree(study, work, ignore=lambda d, ns: skip & set(ns) if d == study else set())
    with open(os.path.join(study, "config", "config.yaml")) as fh:
        cfg = yaml.safe_load(fh)
    pipeline = cfg.get("mode") == "pipeline"
    images = cfg["environments"] if pipeline else \
        {role: cfg[role].get("image") for role in ("generator", "analysis")}
    for role, image in images.items():
        if not image or os.environ.get("SHANNON_RUNTIME", "docker") != "docker":
            continue
        ref, by_id = image, "sha256:" + image.split("@sha256:")[-1]

        def have():
            return any(subprocess.run(["docker", "image", "inspect", r],
                                      capture_output=True).returncode == 0 for r in (ref, by_id))
        tarball = os.path.join(bundle, "environment", f"{role}-image.tar.gz")
        if not have() and os.path.exists(tarball):
            subprocess.run(["docker", "load", "-i", tarball], check=True, capture_output=True)
        if not have():
            subprocess.run(["docker", "pull", ref], capture_output=True)
        if not have():
            rep.add("rerun", FAIL, f"{role} image {ref} unavailable: not local, not in the "
                    "bundle, and pull failed; rebuild it from environment/ (a new digest: "
                    "compare statistically) or publish it")
            return
        rep.add("rerun", INFO, f"{role} image {by_id[:19]}... available; its digest is the pin")
    if not shutil.which("snakemake"):
        rep.add("rerun", FAIL, "snakemake not on PATH")
        return
    log = os.path.join(tmp, "rerun.log")
    with open(log, "w") as lf:
        proc = subprocess.run(["snakemake", "--cores", str(cores)], cwd=work, stdout=lf,
                              stderr=subprocess.STDOUT)
    if proc.returncode:
        with open(log) as fh:
            tail = fh.read()[-600:]
        rep.add("rerun", FAIL, f"workflow failed (exit {proc.returncode}): ...{tail}")
        return
    if pipeline:
        was = _json(os.path.join(study, "results", "summary.json"))["steps"]
        now = _json(os.path.join(work, "results", "summary.json"))["steps"]
        differ, loose, n = [], [], 0
        for name, st in was.items():
            for rel, digest in st["outputs"].items():
                n += 1
                if now.get(name, {}).get("outputs", {}).get(rel) != digest:
                    (differ if st.get("deterministic") else loose).append(rel)
        if differ:
            rep.add("rerun", FAIL, f"{len(differ)} of {n} step outputs did not reproduce: "
                    f"{differ[:5]}")
        else:
            rep.add("rerun", PASS, f"reproduced: all {n - len(loose)} outputs of deterministic "
                    "steps are identical" + (f"; {len(loose)} output(s) of non-deterministic "
                                             f"steps differ, as declared: {loose[:3]}"
                                             if loose else ""))
        check_claims(work, rep, "claims (rerun)")
        return
    old = dict(_numbers(_json(os.path.join(study, "results", "summary.json"))))
    new = dict(_numbers(_json(os.path.join(work, "results", "summary.json"))))
    if old == new:
        rep.add("rerun", PASS, f"reproduced: all {len(old)} numbers in summary.json identical")
    else:
        from .stats import Prediction, compatibility
        worst = (1.0, "")
        for setup in cfg["setups"]:
            for v in cfg["variants"]:
                po = _json(os.path.join(study, "results", "predictions", v, f"{setup}.json"))
                pn = _json(os.path.join(work, "results", "predictions", v, f"{setup}.json"))
                for name, x in po["measurements"].items():
                    y = pn["measurements"].get(name, {"empty": True})
                    if x.get("empty") or y.get("empty"):
                        if bool(x.get("empty")) != bool(y.get("empty")):
                            worst = (0.0, f"{name}/{v}: empty in one run only")
                        continue
                    p = compatibility(Prediction.from_dict(x), Prediction.from_dict(y)).pvalue
                    if p < worst[0]:
                        worst = (p, f"{name}/{v}")
        ok = worst[0] > 1e-3
        rep.add("rerun", PASS if ok else FAIL, "not bit-identical (other platform?); "
                f"predictions {'statistically compatible' if ok else 'INCOMPATIBLE'} within MC "
                f"errors, smallest p = {worst[0]:.3g} ({worst[1] or '-'})")
    check_claims(work, rep, "claims (rerun)")


def main(argv=None) -> int:
    sys.dont_write_bytecode = True
    p = argparse.ArgumentParser(prog="shannon verify", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bundle")
    p.add_argument("--rerun", action="store_true")
    p.add_argument("--source", action="append", default=[], metavar="NAME=PATH",
                   help="use a local checkout of a pinned source instead of fetching it")
    p.add_argument("--paper", metavar="FILE", help="the submitted manuscript (.tex/.md/.txt, "
                   "or .pdf with pdftotext): every number in it must be a claim, a spec "
                   "input or a declared other_number")
    p.add_argument("--citations", action="store_true", help="look every cited reference up "
                   "in INSPIRE-HEP and arXiv (needs network access to them)")
    p.add_argument("--cores", type=int, default=os.cpu_count() or 2)
    p.add_argument("--report", default="verification.md")
    p.add_argument("--keep", action="store_true")
    a = p.parse_args(argv)
    bundle = os.path.abspath(a.bundle)
    overrides = dict(s.split("=", 1) for s in a.source)
    if not os.path.isfile(os.path.join(bundle, "MANIFEST.sha256")):
        raise SystemExit(f"{bundle} is not a Shannon bundle (no MANIFEST.sha256)")
    rep = Report()
    tmp = tempfile.mkdtemp(prefix="shannon-verify-")
    try:
        check_integrity(bundle, rep)
        check_record(bundle, rep)
        pins = _json(os.path.join(bundle, "PINS.json"))
        dirs = fetch_sources(pins, tmp, overrides, rep)
        n_pinned = sum(len(v or {}) for v in (pins.get("sources") or {}).values())
        if len(dirs) == n_pinned:
            check_derivation(bundle, dirs, tmp, rep)
        else:
            rep.add("derivation", FAIL, "skipped: a pinned source could not be fetched")
        check_provenance(bundle, rep)
        check_recompute(bundle, rep)
        check_history(bundle, rep)
        check_physics(bundle, rep)
        check_claims(os.path.join(bundle, "study"), rep)
        check_paper(os.path.join(bundle, "study"), rep, a.paper)
        if a.citations:
            check_citations(os.path.join(bundle, "study"), rep, a.paper)
        if a.rerun:
            # A rerun executes the bundle's workflow files on this machine. Only do that
            # when they are byte for byte what this shannon and the pinned plugins
            # generate; otherwise the bundle could run arbitrary code here.
            trusted = not any(c in ("integrity", "derivation") and st == FAIL
                              for c, st, _d in rep.rows) and \
                any(c == "derivation" and st == PASS for c, st, _d in rep.rows)
            if trusted:
                rerun(bundle, tmp, a.cores, rep)
            else:
                rep.add("rerun", FAIL, "not run: the bundle's workflow and inputs did not "
                        "re-derive from the spec, so executing them here would run code "
                        "that is not the pinned code")
    finally:
        if a.keep:
            print(f"scratch kept at {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    try:
        with open(os.path.join(bundle, "study", "config", "config.yaml")) as fh:
            cfg = yaml.safe_load(fh) or {}
        lvl, why = level(rep, _json(os.path.join(bundle, "PINS.json")), cfg, a.rerun)
        rep.add("level", INFO, f"{lvl} ({LEVELS[lvl]}): {why}")
        check_purpose(bundle, cfg, lvl, rep)
    except (OSError, ValueError) as err:
        rep.add("level", INFO, f"could not be determined: {err}")
    with open(a.report, "w") as fh:
        fh.write(rep.markdown(bundle))
    print(f"\n{'FAIL' if rep.failed else 'PASS'} -- report written to {a.report}")
    return 1 if rep.failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
